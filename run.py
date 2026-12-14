"""Dédoublonnage prudent d'un jeu CRM synthétique."""
from collections import defaultdict
from datetime import date, timedelta
from difflib import SequenceMatcher
from random import Random

from support import setup, tests, save, read, report

AS_OF = date(2026, 12, 1)
FIELDS = ['account_id', 'contact_id', 'email', 'role', 'mis_a_jour', 'statut_contact']
ROLES = {'dir. marketing': 'Marketing', 'resp. com': 'Communication',
         'communication': 'Communication', 'marketing': 'Marketing', 'achats': 'Achats'}
ACTIONS = {'Opposition': ('Exclure de la liste', 'Référent CRM'),
           'Statut inconnu': ('Vérifier le statut', 'Référent CRM'),
           'Changement de poste': ('Confirmer la fonction', 'Commercial'),
           'Profil ancien': ('Actualiser la fiche', 'Commercial'),
           'Champ manquant': ('Compléter les champs', 'Qualité'),
           'En revue': ('Relire avant décision', 'Commercial')}


def stamp(days):
    return (AS_OF - timedelta(days=days)).isoformat()


def age(iso):
    return (AS_OF-date.fromisoformat(iso)).days if iso else 9999


def generate():
    rng = Random(42)
    accounts, contacts, moves, signals, exclusions = [], [], [], [], []
    for i in range(60):
        uid = f'A{i+1:02}'
        accounts.append(dict(account_id=uid, alias=f'Laboratoire {i+1:02}| LAB {i+1:02} ',
                             segment=['Dispositif','Conseil','Recherche'][i%3],
                             pays=['FR','BE','CH'][i%3], domaines=f'Lab{i+1:02}.TEST '))
        if i%7!=4:
            signals.append(dict(account_id=uid, source='Veille simulée', date=stamp(10 if not i else rng.randint(1,100)),
                                signal=['Nouveau catalogue','Salon','Ouverture de site'][i%3]))
    for i in range(1,251):
        a = accounts[(i-1)%60]
        cid = f'C{i:03}'
        role = ['DIR. MARKETING','Resp. com','Achats','communication'][(i-1)%4]
        unknown = 3<=i<=6 or i>17 and i%19==0
        changed = i==7 or i>17 and i%31==0
        contacts.append(dict(contact_id=cid,account_id=a['account_id'],societe=a['alias'].split('|')[i%2],
                             alias_personne='Profil Delta' if i in (8,9) else f'Profil {i:03}',
                             source='Salon' if i%2 else 'CRM', email=f'contact{i}@'+a['domaines'].strip(),
                             role='' if i%23==0 else role, ancienne_fonction='Direction' if changed else '',
                             mis_a_jour=stamp(10 if i<=17 else rng.randint(1,245)),
                             statut_contact='Inconnu' if unknown else 'Validé'))
        if i%5:
            moves.append(dict(contact_id=cid, date=stamp(5 if i==1 else rng.randint(1,120)), type='Atelier simulé'))
        if i in (1,2) or i%27==0:
            exclusions.append(dict(account_id=a['account_id'],contact_id=cid,date=stamp(1)))
    contacts[17:17]=[dict(r) for r in contacts[9:12]]
    for i,r in enumerate(contacts,1):
        r.update(ligne=f'L{i:03}',lot='Témoin' if i<=20 else 'Extension')
    for f,rows in [('accounts',accounts),('interactions',moves),('opportunities',signals),
                   ('contacts',contacts),('exclusions',exclusions)]:
        save(f'data/{f}.csv',rows)


def key(r):
    return r['account_id'], r['contact_id']


def complete(r):
    return sum(bool(r[k].strip()) for k in FIELDS)


def process(rows):
    accounts = {r['account_id']:r for r in read('data/accounts.csv')}
    signals = {r['account_id']:r for r in sorted(read('data/opportunities.csv'),key=lambda r:r['date'])}
    moves = {r['contact_id']:r['date'] for r in sorted(read('data/interactions.csv'),key=lambda r:r['date'])}
    blocked = {key(r) for r in read('data/exclusions.csv')}
    seen, groups, history = {}, defaultdict(list), []
    for r in rows:
        prior=seen.get(r['ligne'])
        if prior and prior!=r:
            raise ValueError(f"Collision de version pour {r['ligne']}")
        if not prior:
            seen[r['ligne']]=r
            if not all(key(r)):
                raise ValueError('Clé de rapprochement vide')
            groups[key(r)].append(r)
    people = []
    for (aid,cid),group in groups.items():
        group.sort(key=lambda r:(r['mis_a_jour'],r['ligne']))
        latest = group[-1]
        account = accounts[aid]
        role = ROLES.get(latest['role'].strip().casefold(),'')
        former=latest['ancienne_fonction'] or next((r['role'] for r in group[:-1]
                 if ROLES.get(r['role'].strip().casefold(),'')!=role),'')
        for r in group[:-1]:
            history.append(dict(contact_id=cid,action='Fusion',avant=r['ligne'],apres=latest['ligne'],source=r['source']))
        if former:
            history.append(dict(contact_id=cid,action='Changement de poste',avant=former,apres=role,source=latest['source']))
        signal=signals.get(aid,{})
        points=[3 if account['segment']=='Dispositif' else 1,
                3 if role in ('Marketing','Communication') else 1 if role else 0,
                2 if age(signal.get('date'))<=45 else 0, 2 if age(moves.get(cid))<=30 else 0]
        email=latest['email'].strip().casefold()
        if email and not email.endswith('.test'):
            raise ValueError('Seuls les domaines fictifs .test sont permis')
        person=dict(**{k:v for k,v in latest.items() if k not in ('societe','email','role')},
                    societe=account['alias'].split('|')[0], domaine=account['domaines'].strip().casefold(),
                    role=role, email=email, segment=account['segment'],
                    provenance=' / '.join(r['ligne']+' '+r['source'] for r in group),
                    derniere_interaction=moves.get(cid,''),signal=signal.get('signal',''),
                    date_signal=signal.get('date',''),score=sum(points),detail=' + '.join(map(str,points)),
                    anciennete=age(latest['mis_a_jour']))
        reason='En revue'
        if person['statut_contact']!='Validé':
            reason='Statut inconnu'
        elif former:
            reason='Changement de poste'
        elif complete(person)<len(FIELDS) or email.split('@')[-1]!=person['domaine']:
            reason='Champ manquant'
        elif person['anciennete']>180:
            reason='Profil ancien'
        # Dernier contrôle, y compris si le score est maximal.
        if (aid,cid) in blocked:
            reason='Opposition'
        action, owner = ACTIONS[reason]
        people.append(dict(**person,motif=reason,action=action,responsable=owner,remplis=complete(person)))
    suggestions=[]
    for i,a in enumerate(people):
        for b in people[i+1:]:
            ratio=SequenceMatcher(None,a['alias_personne'],b['alias_personne']).ratio()
            if ratio>=.97:
                suggestions.append(dict(profil_a=a['contact_id'],compte_a=a['account_id'],
                                        profil_b=b['contact_id'],compte_b=b['account_id'],
                                        motif='Alias proches, clés distinctes',similarite=round(ratio,2)))
    people.sort(key=lambda p:(-p['score'],p['contact_id']))
    return people,history,suggestions


def review(people):
    excluded={key(r) for r in read('data/exclusions.csv')}
    return [{k:p[k] for k in ('contact_id','account_id','societe','role','score','motif','responsable')}
            for p in people if p['motif']=='En revue' and key(p) not in excluded
            and p['statut_contact']=='Validé' and p['email'].endswith('.test')]


def main():
    setup()
    generate()
    rows=read('data/contacts.csv')
    people,history,suggestions=process(rows)
    for name,items in [('profils',people),('journal',history),('rapprochements',suggestions),('revue',review(people))]:
        save('exports/'+name+'.csv',items)
    report(dict(people=people,history=history,suggestions=suggestions,review=review(people),
                source=[dict(lot=r['lot'],remplis=complete(r)) for r in rows]),
           'Revue des contacts CRM','Développement commercial  /  Arrêté au 1er décembre 2026',
           ('#362441','#733b80','#f0e2f6'),['Qualité de la base','Liste de travail','Fiche compte','Historique'])
    tests()


if __name__=='__main__':
    main()
