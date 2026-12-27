select * from loan;
desc loan;

alter table loan
modify column debt_to_income_ratio decimal(10,3),
modify column loan_to_income_ratio decimal(10,3);

-- Q1. Count total customers, defaulters and non-defaulters.
select count(*) as Total_Customers,
sum(case when default_status=1 then 1 end) as Defaulters,
count(case when default_status=0 then 0 end) as Non_Defaulters
from loan;
# 422 defaulters out of 2500

-- Q2. Calculate the overall default rate.
select sum(case when default_status=1 then 1 end)*100/count(*) as Default_Rate from loan;
# overall default rate 16.8%

-- Q3. Calculate default rate by employment_type and order the result from highest to lowest.
select employment_type,count(*) as Customers,avg(default_status)*100 as Defaulters from loan
group by employment_type
order by sum(default_status) desc;
# 45% of unemployed borrowers are defaulters. (roughly 50% is chance that unemployed borrower will become defaulters)

-- Q4. Find the top three loan purposes by total defaulted loan amount.
select loan_purpose,sum(loan_amount) from loan
where default_status = 1
group by loan_purpose
order by sum(loan_amount) desc
limit 3;

-- Q5. Calculate default rate for each credit score bands
select credit_score_band,avg(default_status)*100 as Default_rate from loan
group by credit_score_band;
# 27% of poor credit score are defaulters - 1 in a 4 poor credit score.

-- Q6. Find customers whose loan amount is greater than the average loan amount for their loan purpose.
select *from loan l1
where loan_amount > (select avg(loan_amount) from loan l2
					 where l2.loan_purpose = l1.loan_purpose);
                     
-- Q7. Identify customers with high credit scores who still defaulted.
select * from loan
where credit_score_band = 'Excellent' and default_status = 1;

-- Q8. Find the riskiest combination of employment type and loan purpose.
select employment_type,loan_purpose,count(*) as Customers,
avg(default_status)*100 from loan
group by employment_type,loan_purpose
having count(*)>30
order by avg(default_status)*100 desc;
# Contract employment type and personal loan is the riskiest combination

-- Q9. Find the default rate for customers whose loan amount exceeds their annual income.
select sum(default_status)*100/count(*) as Default_rate from loan
where loan_amount>annual_income;

-- Q10. What are the three largest defaulted loans for each loan purpose?
with cte as ( select loan_amount,loan_purpose,
row_number() over(partition by loan_purpose order by loan_amount desc) as rn
from loan where default_status = 1 )
select * from cte
where rn<4;

-- Q11. Do customers who borrow more than the average for their employment type default more often?
with cte as( select *,avg(loan_amount) over(partition by employment_type) as avg_loan_amount from loan)

select case 
when loan_amount>avg_loan_amount then 'Above Average'
else 'Below Average or equal' end as loan_category,
count(*),sum(default_status),avg(default_status)*100 from cte
group by loan_category;
# 2% difference so we cannot conclude.

-- Q12. How much does the default rate change with each extra missed payment?
with cte as (select missed_payments,avg(default_status)*100 as Default_rate,
lag(avg(default_status) * 100) over (order by missed_payments) as previous_default from loan
group by missed_payments)

select *,(default_rate - previous_default) as `change` from cte;
#1. Customers with zero missed payments have a 12.55% default rate.
#2. After one missed payment, the default rate jumps to 33.05%.

-- Q13. Rank customers by loan_amount within each employment_type.
select customer_id,
employment_type,loan_amount,
row_number() over(partition by employment_type order by loan_amount desc) as `Rank` from loan;

-- Q14. Find the employment type whose default rate differs most from the overall default rate.
with CTE1 as (select employment_type,avg(default_status)*100 as default_rate
from loan
group by employment_type),

CTE2 as (
select avg(default_status)*100 as overall_default_status from loan )

select c1.employment_type, c1.default_rate,
c2.overall_default_status,
abs(c1.default_rate - c2.overall_default_status) as `change`
from CTE1 c1
cross join CTE2 c2
order by `change` desc limit 1;

-- Q15 Which High risk customers haven't defaulted, ordered by loan amount, so the bank can monitor them?
select * from loan
where credit_score_band = 'Poor' and debt_to_income_ratio > 0.40
  and missed_payments > 1 and default_status = 0;

