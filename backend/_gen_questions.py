import json, sys, os
sys.path.insert(0, 'backend')
from app.engine.db_manager import db_manager
from app.engine.sqlite_executor import SQLiteExecutor
from app.engine.types import ExecutionMode

def run(db_id, sql, seed=None):
    db = db_manager.get_by_id(db_id)
    ex = SQLiteExecutor(db.init_ddl, db.seed_dml)
    res = ex.execute_query(sql, custom_seed_dml=seed, mode=ExecutionMode.READ_ONLY)
    if not res.success:
        raise RuntimeError(f"{db_id}: {res.error} | {sql}")
    return res.columns, res.rows

def tc(tid, name, desc, hidden, sql, db_id, seed=None):
    cols, rows = run(db_id, sql, seed)
    return {"id": tid, "name": name, "description": desc, "is_hidden": hidden,
            "custom_seed_dml": seed, "expected_columns": cols, "expected_rows": rows}

# Schemas (trimmed to relevant columns, but accurate)
emp_cols = [
  {"name":"id","type":"INTEGER","is_primary_key":True,"is_foreign_key":False,"references":None,"description":"Unique employee identifier"},
  {"name":"first_name","type":"VARCHAR(50)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Employee first name"},
  {"name":"last_name","type":"VARCHAR(50)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Employee last name"},
  {"name":"email","type":"VARCHAR(120)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Work email"},
  {"name":"department_id","type":"INTEGER","is_primary_key":False,"is_foreign_key":True,"references":"departments.id","description":"Department FK"},
  {"name":"manager_id","type":"INTEGER","is_primary_key":False,"is_foreign_key":True,"references":"employees.id","description":"Manager FK"},
  {"name":"title","type":"VARCHAR(100)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Job title"},
  {"name":"hire_date","type":"DATE","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Hire date"},
  {"name":"status","type":"VARCHAR(20)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"ACTIVE, ON_LEAVE, or TERMINATED"},
]
dept_cols = [
  {"name":"id","type":"INTEGER","is_primary_key":True,"is_foreign_key":False,"references":None,"description":"Department ID"},
  {"name":"name","type":"VARCHAR(80)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Department name"},
  {"name":"budget","type":"DECIMAL(12,2)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Annual budget"},
  {"name":"location","type":"VARCHAR(100)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Location"},
]
salary_cols = [
  {"name":"id","type":"INTEGER","is_primary_key":True,"is_foreign_key":False,"references":None,"description":"Salary record ID"},
  {"name":"employee_id","type":"INTEGER","is_primary_key":False,"is_foreign_key":True,"references":"employees.id","description":"Employee FK"},
  {"name":"base_salary","type":"DECIMAL(10,2)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Base salary"},
  {"name":"bonus","type":"DECIMAL(10,2)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Bonus"},
  {"name":"effective_date","type":"DATE","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Effective date"},
]
cust_cols = [
  {"name":"id","type":"INTEGER","is_primary_key":True,"is_foreign_key":False,"references":None,"description":"Customer ID"},
  {"name":"first_name","type":"VARCHAR(50)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"First name"},
  {"name":"last_name","type":"VARCHAR(50)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Last name"},
  {"name":"name","type":"VARCHAR(100)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Generated full name"},
  {"name":"email","type":"VARCHAR(120)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Email"},
  {"name":"country","type":"VARCHAR(50)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Country"},
  {"name":"city","type":"VARCHAR(60)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"City"},
  {"name":"created_at","type":"DATE","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Registration date"},
]
prod_cols = [
  {"name":"id","type":"INTEGER","is_primary_key":True,"is_foreign_key":False,"references":None,"description":"Product ID"},
  {"name":"category_id","type":"INTEGER","is_primary_key":False,"is_foreign_key":True,"references":"categories.id","description":"Category FK"},
  {"name":"name","type":"VARCHAR(150)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Product name"},
  {"name":"price","type":"DECIMAL(10,2)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Price"},
  {"name":"stock_quantity","type":"INTEGER","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Stock quantity"},
  {"name":"is_active","type":"BOOLEAN","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Active flag"},
]
order_cols = [
  {"name":"id","type":"INTEGER","is_primary_key":True,"is_foreign_key":False,"references":None,"description":"Order ID"},
  {"name":"customer_id","type":"INTEGER","is_primary_key":False,"is_foreign_key":True,"references":"customers.id","description":"Customer FK"},
  {"name":"order_date","type":"DATE","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Order date"},
  {"name":"total_amount","type":"DECIMAL(10,2)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Order total"},
  {"name":"status","type":"VARCHAR(20)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"COMPLETED/SHIPPED/PENDING/CANCELLED"},
]
oi_cols = [
  {"name":"id","type":"INTEGER","is_primary_key":True,"is_foreign_key":False,"references":None,"description":"Line item ID"},
  {"name":"order_id","type":"INTEGER","is_primary_key":False,"is_foreign_key":True,"references":"orders.id","description":"Order FK"},
  {"name":"product_id","type":"INTEGER","is_primary_key":False,"is_foreign_key":True,"references":"products.id","description":"Product FK"},
  {"name":"quantity","type":"INTEGER","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Quantity"},
  {"name":"unit_price","type":"DECIMAL(10,2)","is_primary_key":False,"is_foreign_key":False,"references":None,"description":"Unit price"},
]

q1_sol = "SELECT id, first_name, last_name, title\nFROM employees\nWHERE status = 'ACTIVE'\nORDER BY id ASC;"
q2_sol = "SELECT id, name, stock_quantity\nFROM products\nWHERE stock_quantity = 0;"
q3_sol = "SELECT MAX(base_salary) AS second_highest_salary\nFROM salaries\nWHERE base_salary < (SELECT MAX(base_salary) FROM salaries);"
q4_sol = "SELECT id, first_name, last_name, city\nFROM customers\nWHERE country = 'India'\nORDER BY id ASC;"
q5_sol = "SELECT c.id, c.name, c.email\nFROM customers c\nLEFT JOIN orders o ON c.id = o.customer_id\nWHERE o.id IS NULL\nORDER BY c.id ASC;"
q6_sol = "SELECT d.name AS department_name, COUNT(e.id) AS employee_count\nFROM departments d\nLEFT JOIN employees e ON e.department_id = d.id\nGROUP BY d.id, d.name\nORDER BY d.name ASC;"
q7_sol = "SELECT e.id, (e.first_name || ' ' || e.last_name) AS employee_name, s.base_salary\nFROM employees e\nJOIN salaries s ON s.employee_id = e.id\nWHERE s.base_salary > (SELECT AVG(base_salary) FROM salaries)\nORDER BY s.base_salary DESC;"
q8_sol = "SELECT status, COUNT(*) AS order_count\nFROM orders\nGROUP BY status\nORDER BY order_count DESC;"
q9_sol = "SELECT p.id, p.name, p.price\nFROM products p\nLEFT JOIN order_items oi ON p.id = oi.product_id\nWHERE oi.id IS NULL\nORDER BY p.id ASC;"
q10_sol = "SELECT c.id, c.name, SUM(o.total_amount) AS total_spending\nFROM customers c\nJOIN orders o ON o.customer_id = c.id\nGROUP BY c.id, c.name\nORDER BY total_spending DESC;"

questions = [
  {
    "id":"q-001","slug":"list-active-employees","title":"List Active Employees",
    "topic_id":"top-01","topic":"SELECT","difficulty":"easy",
    "problem_description":"The People Operations team needs a quick roster of currently active staff.\n\nWrite a query to retrieve the `id`, `first_name`, `last_name`, and `title` of all employees whose `status` is `ACTIVE`.\n\nSort the results by `id` in ascending order.",
    "database_id":"db-company","relevant_tables":["employees"],
    "table_schemas":[{"table_name":"employees","description":"Personnel directory including executives, leads, ICs, contractors, and reporting lines","columns":emp_cols}],
    "sample_input_data":{"employees":[{"id":1,"first_name":"Alexander","last_name":"Pierce","title":"Chief Executive Officer","status":"ACTIVE"},{"id":4,"first_name":"David","last_name":"Chen","title":"VP of Engineering","status":"ON_LEAVE"},{"id":5,"first_name":"James","last_name":"Wilson","title":"VP of Product","status":"ACTIVE"}]},
    "expected_output":{}, "starter_code":"-- Retrieve active employees\nSELECT \nFROM employees\nWHERE \nORDER BY ;\n",
    "expected_solution":q1_sol,
    "alternative_solution":"SELECT e.id, e.first_name, e.last_name, e.title\nFROM employees e\nWHERE e.status = 'ACTIVE'\nORDER BY e.id;",
    "hints":["Filter rows with `WHERE status = 'ACTIVE'`.","Select only `id`, `first_name`, `last_name`, and `title`.","Sort with `ORDER BY id ASC` for deterministic output."],
    "detailed_explanation":"Use WHERE to filter only active employees, project the requested columns, and ORDER BY id ASC to produce a stable, predictable result set.",
    "related_concepts":["SELECT","WHERE","ORDER BY","Filtering"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":False
  },
  {
    "id":"q-002","slug":"products-with-no-stock","title":"Products with No Stock",
    "topic_id":"top-02","topic":"WHERE","difficulty":"easy",
    "problem_description":"Inventory managers need to identify out-of-stock products.\n\nFind all products whose `stock_quantity` is zero.\n\nReturn `id`, `name`, and `stock_quantity`.",
    "database_id":"db-ecommerce","relevant_tables":["products"],
    "table_schemas":[{"table_name":"products","description":"Product catalog with pricing and inventory","columns":prod_cols}],
    "sample_input_data":{"products":[{"id":501,"name":"Pro Wireless Mechanical Keyboard","stock_quantity":85},{"id":520,"name":"Vintage Mechanical Calculator (Discontinued)","stock_quantity":0}]},
    "expected_output":{}, "starter_code":"-- Find out-of-stock products\nSELECT \nFROM products\nWHERE ;\n",
    "expected_solution":q2_sol,
    "alternative_solution":"SELECT id, name, stock_quantity\nFROM products\nWHERE stock_quantity <= 0;",
    "hints":["Use a simple equality filter: `stock_quantity = 0`.","Return only the three requested columns."],
    "detailed_explanation":"An equality predicate on stock_quantity isolates products that are out of stock. Selecting explicit columns keeps the output focused and clear.",
    "related_concepts":["WHERE","Comparison operators","Filtering"],
    "order_matters":False,"check_column_names":True,"test_cases":[],"is_interview":False
  },
  {
    "id":"q-003","slug":"second-highest-salary","title":"Second Highest Salary",
    "topic_id":"top-10","topic":"Subqueries","difficulty":"medium",
    "problem_description":"Find the second-highest distinct base salary in the company.\n\nReturn the salary value as `second_highest_salary`.\n\nHandle duplicate salary values correctly.",
    "database_id":"db-company","relevant_tables":["salaries"],
    "table_schemas":[{"table_name":"salaries","description":"Employee annual compensation records","columns":salary_cols}],
    "sample_input_data":{"salaries":[{"employee_id":1,"base_salary":350000.00},{"employee_id":2,"base_salary":280000.00},{"employee_id":3,"base_salary":280000.00}]},
    "expected_output":{}, "starter_code":"-- Find the second-highest distinct base salary\nSELECT \nFROM salaries;\n",
    "expected_solution":q3_sol,
    "alternative_solution":"SELECT DISTINCT base_salary AS second_highest_salary\nFROM salaries\nORDER BY base_salary DESC\nLIMIT 1 OFFSET 1;",
    "hints":["First find the maximum salary, then find the maximum salary below it.","Using DISTINCT or a value comparison handles duplicate salaries correctly.","Alias the result column as `second_highest_salary`."],
    "detailed_explanation":"The inner subquery returns the highest salary. The outer query finds MAX(base_salary) among salaries less than that value, giving the second-highest distinct salary even when duplicates exist.",
    "related_concepts":["Subqueries","MAX","DISTINCT","Aggregation"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":True
  },
  {
    "id":"q-004","slug":"customers-from-india","title":"Customers from India",
    "topic_id":"top-02","topic":"WHERE","difficulty":"easy",
    "problem_description":"Retrieve customer `id`, `first_name`, `last_name`, and `city` for all customers from India.\n\nSort by `id` in ascending order.",
    "database_id":"db-ecommerce","relevant_tables":["customers"],
    "table_schemas":[{"table_name":"customers","description":"Registered customer accounts","columns":cust_cols}],
    "sample_input_data":{"customers":[{"id":112,"first_name":"Priya","last_name":"Sharma","city":"Bangalore","country":"India"},{"id":121,"first_name":"Ananya","last_name":"Patel","city":"Mumbai","country":"India"}]},
    "expected_output":{}, "starter_code":"-- Customers from India\nSELECT \nFROM customers\nWHERE \nORDER BY ;\n",
    "expected_solution":q4_sol,
    "alternative_solution":"SELECT id, first_name, last_name, city\nFROM customers\nWHERE country IN ('India')\nORDER BY id;",
    "hints":["Filter by `country = 'India'`.","Sort by `id` ascending for deterministic results."],
    "detailed_explanation":"This query applies a WHERE filter on country and orders by id ASC. It is a straightforward filtering-and-sorting pattern.",
    "related_concepts":["WHERE","ORDER BY","Filtering"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":False
  },
  {
    "id":"q-005","slug":"customers-never-placed-order","title":"Customers Who Never Placed an Order",
    "topic_id":"top-09","topic":"LEFT JOIN","difficulty":"medium",
    "problem_description":"Find customers who have never placed an order.\n\nReturn `id`, `name`, and `email`.\n\nUse an appropriate JOIN-based or NOT EXISTS solution.\n\nSort by `id` ascending.",
    "database_id":"db-ecommerce","relevant_tables":["customers","orders"],
    "table_schemas":[
      {"table_name":"customers","description":"Registered customer accounts","columns":cust_cols},
      {"table_name":"orders","description":"Customer order records","columns":order_cols}
    ],
    "sample_input_data":{"customers":[{"id":101,"name":"Sophia Chen","email":"sophia.c@example.com"},{"id":201,"name":"Brandon Stark","email":"brandon.s@example.com"}],"orders":[{"id":1001,"customer_id":101}]},
    "expected_output":{}, "starter_code":"-- Customers who never placed an order\nSELECT \nFROM customers c\nLEFT JOIN orders o ON ...\nWHERE ...\nORDER BY ...;\n",
    "expected_solution":q5_sol,
    "alternative_solution":"SELECT c.id, c.name, c.email\nFROM customers c\nWHERE NOT EXISTS (\n  SELECT 1 FROM orders o WHERE o.customer_id = c.id\n)\nORDER BY c.id ASC;",
    "hints":["LEFT JOIN customers to orders on customer id.","Rows with no matching order will have NULLs on the orders side; filter with `o.id IS NULL`.","NOT EXISTS is an equivalent anti-join pattern."],
    "detailed_explanation":"An anti-join finds rows in one table with no match in another. LEFT JOIN + IS NULL and NOT EXISTS are both correct and commonly used patterns.",
    "related_concepts":["LEFT JOIN","Anti-join","NOT EXISTS","NULL filtering"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":True
  },
  {
    "id":"q-006","slug":"employee-count-by-department","title":"Employee Count by Department",
    "topic_id":"top-06","topic":"GROUP BY","difficulty":"easy",
    "problem_description":"Display each department name and the total number of employees belonging to it.\n\nReturn `department_name` and `employee_count`.\n\nInclude departments with zero employees if applicable.\n\nSort by `department_name` ascending.",
    "database_id":"db-company","relevant_tables":["departments","employees"],
    "table_schemas":[
      {"table_name":"departments","description":"Company business divisions","columns":dept_cols},
      {"table_name":"employees","description":"Personnel directory","columns":emp_cols}
    ],
    "sample_input_data":{"departments":[{"id":1,"name":"Executive"},{"id":8,"name":"Research & Development"}],"employees":[{"id":1,"department_id":1}]},
    "expected_output":{}, "starter_code":"-- Employee count by department\nSELECT \nFROM departments d\nLEFT JOIN employees e ON ...\nGROUP BY ...\nORDER BY ...;\n",
    "expected_solution":q6_sol,
    "alternative_solution":"SELECT d.name AS department_name, COUNT(e.id) AS employee_count\nFROM departments d\nLEFT JOIN employees e ON d.id = e.department_id\nGROUP BY d.name\nORDER BY department_name ASC;",
    "hints":["Use LEFT JOIN so departments with zero employees are included.","`COUNT(e.id)` counts only non-null employee matches.","Group by department and order by department_name."],
    "detailed_explanation":"LEFT JOIN preserves all departments. COUNT(e.id) ignores NULLs produced for departments without employees, returning 0. GROUP BY creates one row per department.",
    "related_concepts":["GROUP BY","COUNT","LEFT JOIN","Aggregation"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":False
  },
  {
    "id":"q-007","slug":"employees-earning-above-average-salary","title":"Employees Earning Above Average Salary",
    "topic_id":"top-10","topic":"Subqueries","difficulty":"medium",
    "problem_description":"Find employees whose base salary is greater than the overall average base salary.\n\nReturn `id`, `employee_name`, and `base_salary`.\n\nSort by `base_salary` in descending order.",
    "database_id":"db-company","relevant_tables":["employees","salaries"],
    "table_schemas":[
      {"table_name":"employees","description":"Personnel directory","columns":emp_cols},
      {"table_name":"salaries","description":"Employee compensation records","columns":salary_cols}
    ],
    "sample_input_data":{"employees":[{"id":1,"first_name":"Alexander","last_name":"Pierce"}],"salaries":[{"employee_id":1,"base_salary":350000.00}]},
    "expected_output":{}, "starter_code":"-- Employees earning above average salary\nSELECT \nFROM employees e\nJOIN salaries s ON ...\nWHERE ...\nORDER BY ...;\n",
    "expected_solution":q7_sol,
    "alternative_solution":"SELECT e.id, e.first_name || ' ' || e.last_name AS employee_name, s.base_salary\nFROM employees e\nINNER JOIN salaries s ON e.id = s.employee_id\nWHERE s.base_salary > (SELECT AVG(base_salary) FROM salaries)\nORDER BY s.base_salary DESC, e.id ASC;",
    "hints":["Compute average salary with a scalar subquery: `(SELECT AVG(base_salary) FROM salaries)`.","Join employees to salaries on `e.id = s.employee_id`.","Build `employee_name` by concatenating first and last name."],
    "detailed_explanation":"A scalar subquery computes the overall average salary. The outer query joins employees and salaries, filters rows above that average, and sorts by salary descending.",
    "related_concepts":["Subqueries","AVG","JOIN","ORDER BY"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":True
  },
  {
    "id":"q-008","slug":"orders-count-by-status","title":"Orders Count by Status",
    "topic_id":"top-05","topic":"Aggregations","difficulty":"easy",
    "problem_description":"Display each order `status` and the total number of orders belonging to that status.\n\nReturn `status` and `order_count`.\n\nSort by `order_count` in descending order.",
    "database_id":"db-ecommerce","relevant_tables":["orders"],
    "table_schemas":[{"table_name":"orders","description":"Customer order records","columns":order_cols}],
    "sample_input_data":{"orders":[{"id":1001,"status":"COMPLETED"},{"id":1020,"status":"SHIPPED"},{"id":1028,"status":"CANCELLED"}]},
    "expected_output":{}, "starter_code":"-- Count orders by status\nSELECT \nFROM orders\nGROUP BY \nORDER BY ;\n",
    "expected_solution":q8_sol,
    "alternative_solution":"SELECT status, COUNT(id) AS order_count\nFROM orders\nGROUP BY status\nORDER BY order_count DESC, status ASC;",
    "hints":["Use `COUNT(*)` to count rows per status.","Group by `status`.","Order by `order_count` descending."],
    "detailed_explanation":"GROUP BY status creates one row per status value. COUNT(*) counts orders in each group, and ORDER BY order_count DESC ranks statuses by frequency.",
    "related_concepts":["COUNT","GROUP BY","ORDER BY","Aggregation"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":False
  },
  {
    "id":"q-009","slug":"products-never-ordered","title":"Products Never Ordered",
    "topic_id":"top-08","topic":"JOIN / NOT EXISTS","difficulty":"medium",
    "problem_description":"Find products that have never appeared in the `order_items` table.\n\nReturn `id`, `name`, and `price`.\n\nSort by `id` ascending.",
    "database_id":"db-ecommerce","relevant_tables":["products","order_items"],
    "table_schemas":[
      {"table_name":"products","description":"Product catalog","columns":prod_cols},
      {"table_name":"order_items","description":"Order line items","columns":oi_cols}
    ],
    "sample_input_data":{"products":[{"id":501,"name":"Pro Wireless Mechanical Keyboard","price":149.99},{"id":520,"name":"Vintage Mechanical Calculator (Discontinued)","price":89.00}],"order_items":[{"id":1,"product_id":501}]},
    "expected_output":{}, "starter_code":"-- Products never ordered\nSELECT \nFROM products p\nLEFT JOIN order_items oi ON ...\nWHERE ...\nORDER BY ...;\n",
    "expected_solution":q9_sol,
    "alternative_solution":"SELECT p.id, p.name, p.price\nFROM products p\nWHERE NOT EXISTS (\n  SELECT 1 FROM order_items oi WHERE oi.product_id = p.id\n)\nORDER BY p.id ASC;",
    "hints":["LEFT JOIN products to order_items on product id.","Products with no matching order_items will have NULL order_items columns.","Filter with `oi.id IS NULL`, or use NOT EXISTS."],
    "detailed_explanation":"This anti-join returns products with no matching rows in order_items. Both LEFT JOIN ... IS NULL and NOT EXISTS are efficient, readable solutions.",
    "related_concepts":["LEFT JOIN","NOT EXISTS","Anti-join"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":True
  },
  {
    "id":"q-010","slug":"total-spending-by-customer","title":"Total Spending by Customer",
    "topic_id":"top-05","topic":"JOIN and Aggregations","difficulty":"medium",
    "problem_description":"Display each customer `id`, `name`, and their total order amount as `total_spending`.\n\nInclude only customers who have placed at least one order.\n\nSort by `total_spending` in descending order.",
    "database_id":"db-ecommerce","relevant_tables":["customers","orders"],
    "table_schemas":[
      {"table_name":"customers","description":"Registered customer accounts","columns":cust_cols},
      {"table_name":"orders","description":"Customer order records","columns":order_cols}
    ],
    "sample_input_data":{"customers":[{"id":101,"name":"Sophia Chen"}],"orders":[{"id":1001,"customer_id":101,"total_amount":648.99}]},
    "expected_output":{}, "starter_code":"-- Total spending by customer\nSELECT \nFROM customers c\nJOIN orders o ON ...\nGROUP BY ...\nORDER BY ...;\n",
    "expected_solution":q10_sol,
    "alternative_solution":"SELECT c.id, c.name, SUM(o.total_amount) AS total_spending\nFROM customers c\nINNER JOIN orders o ON c.id = o.customer_id\nGROUP BY c.id, c.name\nORDER BY total_spending DESC, c.id ASC;",
    "hints":["JOIN customers and orders on `customer_id`.","Use `SUM(o.total_amount)` and alias it as `total_spending`.","GROUP BY customer id and name; INNER JOIN naturally excludes customers with no orders."],
    "detailed_explanation":"INNER JOIN keeps only customers with orders. GROUP BY customer produces one row per customer, SUM aggregates order totals, and ORDER BY total_spending DESC ranks highest spenders first.",
    "related_concepts":["JOIN","GROUP BY","SUM","ORDER BY","Aggregation"],
    "order_matters":True,"check_column_names":True,"test_cases":[],"is_interview":False
  }
]

# Compute expected outputs and test cases from actual DBs
for q in questions:
    db = q['database_id']
    sol = q['expected_solution']
    cols, rows = run(db, sol)
    q['expected_output'] = {"columns": cols, "sample_rows": rows[:5], "total_row_count": len(rows)}

    pub = tc(f"tc-{q['id']}-pub", "Public - Baseline", "Validates the solution against the default dataset.", False, sol, db, None)
    seeds = {
        "q-001": "UPDATE employees SET status='TERMINATED' WHERE id=1; INSERT INTO employees (id, first_name, last_name, email, department_id, manager_id, title, hire_date, status) VALUES (1001,'Nina','Patel','nina.patel@company.com',2,6,'Software Engineer','2024-01-10','ACTIVE');",
        "q-002": "UPDATE products SET stock_quantity = 0 WHERE id = 501; UPDATE products SET stock_quantity = 5 WHERE id = 520;",
        "q-003": "INSERT INTO salaries (id, employee_id, base_salary, bonus, effective_date) VALUES (9991, 1, 400000.00, 0, '2025-01-01');",
        "q-004": "INSERT INTO customers (id, first_name, last_name, email, country, city, created_at) VALUES (999,'Ravi','Kumar','ravi.k@example.in','India','Delhi','2024-01-01'); UPDATE customers SET country='USA' WHERE id=112;",
        "q-005": "INSERT INTO customers (id, first_name, last_name, email, country, city, created_at) VALUES (998,'Test','NoOrder','test.noorder@example.com','USA','Boston','2024-01-01'); INSERT INTO orders (id, customer_id, order_date, total_amount, status) VALUES (9999,201,'2024-02-01',10.00,'COMPLETED');",
        "q-006": "INSERT INTO departments (id, name, budget, location) VALUES (99,'QA Sandbox',100000,'Remote');",
        "q-007": "INSERT INTO salaries (id, employee_id, base_salary, bonus, effective_date) VALUES (9992, 60, 999999.00, 0, '2025-01-01');",
        "q-008": "INSERT INTO orders (id, customer_id, order_date, total_amount, status) VALUES (9998,101,'2024-05-01',10.00,'PENDING'); INSERT INTO orders (id, customer_id, order_date, total_amount, status) VALUES (9997,102,'2024-05-02',10.00,'PENDING');",
        "q-009": "INSERT INTO products (id, category_id, name, price, stock_quantity, is_active) VALUES (999,1,'Unordered Test Product',9.99,10,1); INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES (9999,1001,520,1,89.00);",
        "q-010": "INSERT INTO orders (id, customer_id, order_date, total_amount, status) VALUES (9997,201,'2024-05-01',500.00,'COMPLETED');",
    }
    hid = tc(f"tc-{q['id']}-hid", "Hidden - Edge Case", "Validates the solution with modified data.", True, sol, db, seeds[q['id']])
    q['test_cases'] = [pub, hid]

out = 'backend/app/question_bank/questions.json'
with open(out, 'w', encoding='utf-8') as f:
    json.dump(questions, f, indent=2)
print('wrote', len(questions))
for q in questions:
    print(q['id'], q['is_interview'], q['difficulty'], q['database_id'], q['expected_output']['total_row_count'])
