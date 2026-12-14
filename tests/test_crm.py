import unittest
from collections import Counter
from run import process, review, key
from support import read


class Contacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=read('data/contacts.csv')
        cls.people,cls.history,cls.fuzzy=process(cls.raw)

    def test_temoin(self):
        people,_,_ = process(self.raw[:20])
        self.assertEqual(len(people),17)
        self.assertEqual(Counter(r['motif'] for r in people),
                         {'Opposition':2,'Statut inconnu':4,'Changement de poste':1,'En revue':10})
        self.assertEqual(len(review(people)),10)

    def test_provenance(self):
        self.assertEqual(len(self.people),250)
        self.assertEqual(len({r['account_id'] for r in self.people}),60)
        self.assertEqual(len(self.raw)-len(self.people),sum(r['action']=='Fusion' for r in self.history))
        self.assertEqual(sum(r['action']=='Changement de poste' for r in self.history),
                         sum(bool(r['ancienne_fonction']) for r in self.raw))
        self.assertEqual(len({key(r) for r in self.people}),250)

    def test_homonymes(self):
        self.assertTrue(any({r['profil_a'],r['profil_b']}=={'C008','C009'}
                            and r['compte_a']!=r['compte_b'] for r in self.fuzzy))

    def test_opposition(self):
        allowed={key(r) for r in read('exports/revue.csv')}
        self.assertEqual(allowed,{key(r) for r in review(self.people)})
        self.assertFalse(allowed & {key(r) for r in read('data/exclusions.csv')})
        best=next(p for p in self.people if p['contact_id']=='C001')
        self.assertEqual(best['score'],10)
        self.assertNotIn(key(best),allowed)
        for p in self.people:
            self.assertTrue(p['email'].endswith('.test'))
            if key(p) in allowed:
                self.assertEqual(p['statut_contact'],'Validé')
                self.assertLessEqual(p['anciennete'],180)
                self.assertEqual(p['motif'],'En revue')

    def test_rejeu_et_collision(self):
        self.assertEqual(process(self.raw*2), (self.people,self.history,self.fuzzy))
        with self.assertRaises(ValueError):
            process(self.raw+[dict(self.raw[0],source='Inattendu')])
        with self.assertRaises(ValueError):
            process([dict(self.raw[0],email='adresse@domaine.invalid')])

    def test_seuil_anciennete(self):
        self.assertEqual(process([dict(self.raw[7],mis_a_jour='2026-06-04')])[0][0]['motif'],'En revue')
        self.assertEqual(process([dict(self.raw[7],mis_a_jour='2026-06-03')])[0][0]['motif'],'Profil ancien')
