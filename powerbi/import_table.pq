// Blank query named ImportRetailTable; RootFolder is a Text parameter ending in / or \.
// Example query: = ImportRetailTable("fact_transaction")
(TableName as text) as table =>
let
    Source = Csv.Document(File.Contents(RootFolder & TableName & ".csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = if TableName = "fact_transaction" then
        Table.TransformColumnTypes(Headers, {
            {"line_id", Int64.Type}, {"invoice_no", type text},
            {"customer_key", type text}, {"product_key", type text},
            {"country_key", type text}, {"date_key", type text},
            {"quantity", type number}, {"unit_price", type number},
            {"line_value", type number}, {"is_valid_sale", Int64.Type},
            {"is_return", Int64.Type}}, "en-GB")
        else Table.TransformColumnTypes(Headers,
            List.Transform(Table.ColumnNames(Headers), each {_, type text}), "en-GB")
in Typed
