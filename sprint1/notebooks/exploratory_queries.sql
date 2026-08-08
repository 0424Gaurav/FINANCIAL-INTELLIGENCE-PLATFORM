-- Sprint 1 exploratory queries
SELECT COUNT(*) AS company_count FROM companies;
SELECT COUNT(*) AS profitandloss_rows FROM profitandloss;
SELECT COUNT(*) AS stock_price_rows FROM stock_prices;
SELECT company_id, year, sales FROM profitandloss ORDER BY year DESC LIMIT 10;
