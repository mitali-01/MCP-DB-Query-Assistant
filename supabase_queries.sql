-- copy paste these queries in your supabase sql editor 

-- 1. Table Definition (you can use a different type of table and alter the prompt accordingly in main.py)
create table sales (
    id serial primary key,
    region text,
    product text,
    price numeric,
    quantity integer,
    date date,
    customer text,
    salesperson text
);

--2. Edge function that will be triggered through API Call - modify according to your database
create or replace function execute_raw_sql(query text)
returns json as $$
declare
    result json;
    clean_query text;
begin
    -- Remove any trailing semicolons or spaces
    clean_query := trim(both ';' from query);

    -- Execute safely and return results as JSON
    execute 'select json_agg(t) from (' || clean_query || ') t' into result;
    return coalesce(result, '[]'::json);
exception
    when others then
        return json_build_object('error', SQLERRM);
end;
$$ language plpgsql security definer;

-- adding example values for testing (not required if you're using your own data)
INSERT INTO sales (region, product, price, quantity, date, customer, salesperson)
VALUES
('Delhi', 'TV', 35000, 78, '2025-08-03', 'Rohit Sharma', 'Ananya Mehta'),
('Mumbai', 'Refrigerator', 30000, 64, '2025-09-10', 'Priya Verma', 'Ravi Kapoor'),
('Bengaluru', 'Washing Machine', 25000, 91, '2025-10-15', 'Amit Patel', 'Sneha Iyer'),
('Chennai', 'Microwave', 12000, 43, '2025-08-25', 'Neha Gupta', 'Karan Malhotra'),
('Kolkata', 'Air Conditioner', 40000, 59, '2025-09-18', 'Manish Singh', 'Ravi Kapoor'),
('Hyderabad', 'Mixer Grinder', 5000, 32, '2025-10-02', 'Anjali Das', 'Ananya Mehta'),
('Pune', 'Water Purifier', 10000, 71, '2025-08-29', 'Sandeep Nair', 'Rajesh Kumar'),
('Ahmedabad', 'Ceiling Fan', 2500, 66, '2025-10-10', 'Deepa Joshi', 'Sneha Iyer'),
('Jaipur', 'Induction Cooktop', 4000, 22, '2025-09-22', 'Arjun Reddy', 'Megha Sharma'),
('Lucknow', 'Geyser', 8000, 53, '2025-08-19', 'Kiran Patel', 'Ravi Kapoor'),

('Delhi', 'Air Conditioner', 40000, 61, '2025-09-06', 'Vivek Tiwari', 'Ananya Mehta'),
('Mumbai', 'Ceiling Fan', 2500, 97, '2025-09-13', 'Sneha Rao', 'Karan Malhotra'),
('Bengaluru', 'Water Purifier', 10000, 81, '2025-10-05', 'Rohit Sharma', 'Rajesh Kumar'),
('Chennai', 'Mixer Grinder', 5000, 48, '2025-08-22', 'Pooja Menon', 'Megha Sharma'),
('Kolkata', 'Microwave', 12000, 15, '2025-09-29', 'Amit Patel', 'Sneha Iyer'),
('Hyderabad', 'Geyser', 8000, 72, '2025-09-09', 'Neha Gupta', 'Ravi Kapoor'),
('Pune', 'Refrigerator', 30000, 67, '2025-10-20', 'Anjali Das', 'Rajesh Kumar'),
('Ahmedabad', 'Washing Machine', 25000, 50, '2025-08-31', 'Manish Singh', 'Karan Malhotra'),
('Jaipur', 'Induction Cooktop', 4000, 27, '2025-09-04', 'Priya Verma', 'Ananya Mehta'),
('Lucknow', 'TV', 35000, 39, '2025-09-26', 'Deepa Joshi', 'Sneha Iyer'),

('Delhi', 'Microwave', 12000, 74, '2025-08-28', 'Sandeep Nair', 'Rajesh Kumar'),
('Mumbai', 'Washing Machine', 25000, 44, '2025-10-17', 'Rohit Sharma', 'Megha Sharma'),
('Bengaluru', 'Refrigerator', 30000, 82, '2025-09-30', 'Amit Patel', 'Karan Malhotra'),
('Chennai', 'Ceiling Fan', 2500, 96, '2025-10-08', 'Anjali Das', 'Ananya Mehta'),
('Kolkata', 'Induction Cooktop', 4000, 40, '2025-08-26', 'Priya Verma', 'Ravi Kapoor'),
('Hyderabad', 'TV', 35000, 62, '2025-09-25', 'Neha Gupta', 'Sneha Iyer'),
('Pune', 'Water Purifier', 10000, 28, '2025-09-16', 'Manish Singh', 'Rajesh Kumar'),
('Ahmedabad', 'Mixer Grinder', 5000, 34, '2025-10-01', 'Kiran Patel', 'Ananya Mehta'),
('Jaipur', 'Geyser', 8000, 57, '2025-09-14', 'Arjun Reddy', 'Megha Sharma'),
('Lucknow', 'Air Conditioner', 40000, 23, '2025-08-17', 'Pooja Menon', 'Ravi Kapoor'),

('Delhi', 'Water Purifier', 10000, 78, '2025-09-08', 'Sneha Rao', 'Rajesh Kumar'),
('Mumbai', 'Geyser', 8000, 54, '2025-10-11', 'Neha Gupta', 'Ananya Mehta'),
('Bengaluru', 'Ceiling Fan', 2500, 89, '2025-09-01', 'Rohit Sharma', 'Karan Malhotra'),
('Chennai', 'Washing Machine', 25000, 42, '2025-08-15', 'Priya Verma', 'Sneha Iyer'),
('Kolkata', 'Mixer Grinder', 5000, 17, '2025-10-21', 'Manish Singh', 'Rajesh Kumar'),
('Hyderabad', 'Microwave', 12000, 38, '2025-08-23', 'Pooja Menon', 'Megha Sharma'),
('Pune', 'TV', 35000, 68, '2025-09-05', 'Anjali Das', 'Ravi Kapoor'),
('Ahmedabad', 'Refrigerator', 30000, 95, '2025-09-28', 'Neha Gupta', 'Ananya Mehta'),
('Jaipur', 'Air Conditioner', 40000, 51, '2025-10-04', 'Vivek Tiwari', 'Karan Malhotra'),
('Lucknow', 'Induction Cooktop', 4000, 25, '2025-10-12', 'Kiran Patel', 'Sneha Iyer'),

('Delhi', 'Geyser', 8000, 45, '2025-08-30', 'Rohit Sharma', 'Rajesh Kumar'),
('Mumbai', 'Water Purifier', 10000, 33, '2025-09-11', 'Priya Verma', 'Ananya Mehta'),
('Bengaluru', 'Mixer Grinder', 5000, 61, '2025-10-13', 'Manish Singh', 'Ravi Kapoor'),
('Chennai', 'TV', 35000, 49, '2025-09-19', 'Neha Gupta', 'Karan Malhotra'),
('Kolkata', 'Washing Machine', 25000, 36, '2025-10-19', 'Amit Patel', 'Sneha Iyer'),
('Hyderabad', 'Microwave', 12000, 88, '2025-08-20', 'Anjali Das', 'Rajesh Kumar'),
('Pune', 'Ceiling Fan', 2500, 92, '2025-09-27', 'Deepa Joshi', 'Ananya Mehta'),
('Ahmedabad', 'Air Conditioner', 40000, 56, '2025-10-09', 'Pooja Menon', 'Megha Sharma'),
('Jaipur', 'Refrigerator', 30000, 41, '2025-09-07', 'Vivek Tiwari', 'Ravi Kapoor'),
('Lucknow', 'Geyser', 8000, 47, '2025-10-03', 'Sneha Rao', 'Karan Malhotra');