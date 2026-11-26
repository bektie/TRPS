INSERT INTO credentials(code,name,valid_from,valid_until) VALUES ('DEMO-01','Учебный сотрудник',now()-interval '1 day',now()+interval '30 days') ON CONFLICT DO NOTHING;
