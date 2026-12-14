# Databricks notebook source
# MAGIC %md
# MAGIC # Gold: daily revenue
# MAGIC Aggregates `orders` into revenue per day and country.

# COMMAND ----------

dbutils.widgets.text("catalog", "")
dbutils.widgets.text("schema", "")

catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")
source = f"{catalog}.{schema}.orders"
target = f"{catalog}.{schema}.daily_revenue"

# COMMAND ----------

from pyspark.sql import functions as F

daily_revenue = (
    spark.table(source)
    .groupBy("order_date", "country")
    .agg(
        F.round(F.sum(F.col("price") * F.col("quantity")), 2).alias("revenue"),
        F.count("*").alias("orders"),
    )
)

# COMMAND ----------

daily_revenue.write.mode("overwrite").saveAsTable(target)

print(f"Wrote {daily_revenue.count()} rows to {target}")
