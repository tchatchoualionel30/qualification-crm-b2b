let
    Lire = (f as text) => Table.PromoteHeaders(
        Csv.Document(File.Contents(Dossier & "/" & f),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Profils = Lire("exports/profils.csv"),
    Exclusions = Lire("data/exclusions.csv"),
    Types = Table.TransformColumnTypes(Profils,{{"score", Int64.Type}, {"anciennete", Int64.Type}, {"mis_a_jour", type date}}, "en-US"),
    Admissibles = Table.SelectRows(Types, each [motif]="En revue" and [statut_contact]="Validé"
        and [anciennete]<=180 and Text.EndsWith([email],".test")),
    SansOpposition = Table.NestedJoin(Admissibles, {"account_id","contact_id"}, Exclusions,
        {"account_id","contact_id"}, "Oppositions", JoinKind.LeftAnti),
    Colonnes = Table.SelectColumns(SansOpposition,{"contact_id","account_id","societe","role","score","motif","responsable"}),
    Resultat = Table.Sort(Colonnes, {{"score",Order.Descending},{"contact_id",Order.Ascending}})
in Resultat
