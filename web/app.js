const all='Tous',state={lot:'Base entière',motif:all,compte:'A01'};
function account(id){state.compte=id;go(2)}
function queue(reason){state.motif=reason;go(1)}
function draw(){
 const focus=state.lot==='20 lignes témoins';
 const scope=x=>!focus||x.lot==='Témoin';
 const a=D.people.filter(scope),raw=D.source.filter(scope),ids=new Set(a.map(x=>x.contact_id));
 const hist=D.history.filter(x=>ids.has(x.contact_id)), eligible=D.review.filter(x=>ids.has(x.contact_id));
 const count=k=>a.filter(x=>x.motif===k).length;
 const active=a.filter(x=>state.motif===all||state.motif===x.motif);
 exported=eligible.filter(x=>active.some(y=>y.contact_id===x.contact_id));
 if(!a.some(x=>x.account_id===state.compte))state.compte='A01';
 let options=select('lot','Périmètre',['Base entière','20 lignes témoins']);
 if(page===1)options+=select('motif','Motif',[all,...uniq(D.people,'motif')]);
 if(page===2)options+=select('compte','Compte',uniq(a,'account_id'));
 $('filters').innerHTML=options+'<div class="grow">'+btn('Voir l’opposition à 10/10',"account('A01')")+' '+(exported.length&&page===1?btn('Exporter la revue ('+exported.length+')',"download('revue',exported)",'primary'):btn('Profils à relire',"queue('En revue')",'primary'))+'</div>';
 const color=x=>tag(x,x==='En revue'?'ok':'alert');
 if(page===0){
 const ready=eligible.length;
 $('view').innerHTML=kpis(['Profils à relire',fmt(ready),'Validés hors opposition'],['Profils distincts',a.length,raw.length+' lignes source'],['Doublons confirmés',raw.length-a.length,pct(raw.length-a.length,raw.length)+' des lignes'],['Profils anciens',a.filter(x=>x.anciennete>180).length,'Mise à jour au-delà de 180 jours'],['Oppositions',count('Opposition'),'Exclusion systématique'])+
 notice('<b>'+fmt(a.length-ready)+' profils bloqués.</b> Vérifier en priorité les changements de poste et les statuts inconnus.',btn('Ouvrir la file',"queue(all)"))+
 grid(box('Décisions de qualification','Un motif prioritaire par profil. Cliquer sur un motif pour consulter le détail.',uniq(a,'motif').sort((x,y)=>count(y)-count(x)).map(k=>bar(btn(k,"queue('"+k+"')",'link'),count(k),a.length,count(k),k==='En revue'?'#087467':'#864990')).join('')),box('Du fichier source à la revue','La complétude porte sur six champs. Un statut inconnu est renseigné mais bloque la sélection.',table(['Mesure','Source','Après traitement'],[['Enregistrements',raw.length,a.length],['Complétude',pct(sum(raw,'remplis'),raw.length*6,2),pct(sum(a,'remplis'),a.length*6,2)],['Doublons de clé',raw.length-a.length,0],['Entrées en revue','—',ready]])+'<h3>Homonymes conservés</h3><p>Le même alias apparaît dans les comptes A08 et A09. La différence de clé empêche toute fusion automatique.</p><div class="tools">'+btn('Consulter les rapprochements','go(3)')+'</div>'));
 }else if(page===1){
 $('view').innerHTML=notice('<b>'+active.length+' profils dans la sélection.</b> La liste de revue contient '+exported.length+' lignes et ne déclenche aucun envoi.')+box('Liste de travail','Cliquer sur un compte pour expliquer un score. Les oppositions restent prioritaires.',table(['Compte','Profil','Fonction','Score','Motif','Action','Responsable','Sources'],active.map(x=>[btn(x.societe,"account('"+x.account_id+"')",'link'),x.contact_id,x.role||'À préciser',x.score+'/10',color(x.motif),x.action,x.responsable,x.provenance])));
 }else if(page===2){
 let accounts=a.filter(x=>x.account_id===state.compte),first=accounts[0];
 $('view').innerHTML=notice('<b>'+first.societe+' / '+first.segment+'</b> — '+first.domaine,btn('Retour à la liste','go(1)'))+grid(box('Dernier signal',first.date_signal||'Aucune date','<div class="big" style="font-size:30px">'+(first.signal||'Aucun signal')+'</div><p>Source simulée de veille commerciale.</p>'),box('Composition du score','Les points se lisent de gauche à droite.','<h3>Compte + fonction + signal + interaction</h3><p>Maximum de 3 + 3 + 2 + 2. Un bon score ne lève aucun blocage.</p>'))+box('Contacts du compte','Les profils sont classés par score décroissant.',table(['Profil','Alias','Fonction','Dernier échange','Calcul','Score','Décision'],accounts.map(x=>[x.contact_id,x.alias_personne,x.role||'À préciser',x.derniere_interaction||'Aucun',x.detail,x.score+'/10',color(x.motif)])));
 }else{
 $('view').innerHTML=box('Rapprochements manuels','Le seuil de similarité de 97 % sert uniquement à proposer une vérification.',table(['Profil','Compte','Autre profil','Compte','Proximité','Décision'],D.suggestions.filter(x=>ids.has(x.profil_a)&&ids.has(x.profil_b)).map(x=>[x.profil_a,x.compte_a,x.profil_b,x.compte_b,pct(x.similarite,1),'Conserver séparément'])))+box('Historique des transformations','Les lignes source restent disponibles dans le fichier de contacts.',table(['Profil','Opération','Avant','Après','Source'],hist.map(x=>[x.contact_id,x.action,x.avant,x.apres,x.source])));
 }
}
