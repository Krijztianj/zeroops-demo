# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze: orders
# MAGIC Generates synthetic orders and overwrites the `orders` table.

# COMMAND ----------

dbutils.widgets.text("catalog", "")
dbutils.widgets.text("schema", "")

catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")
target = f"{catalog}.{schema}.orders"

# COMMAND ----------

from pyspark.sql import functions as F

orders = spark.range(5000).select(
    F.col("id").alias("order_id"),
    F.expr("date_add(current_date(), -cast(rand() * 30 AS INT))").alias("order_date"),
    F.expr("element_at(array('DK', 'SE', 'NO', 'FI'), cast(rand() * 4 AS INT) + 1)").alias("country"),
    F.expr("cast(rand() * 5 AS INT) + 1").alias("quantity"),
    F.round(F.rand() * 490 + 10, 2).alias("price"),
)

# COMMAND ----------

(
    orders.write.mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable(target)
)

print(f"Wrote {orders.count()} rows to {target}")

