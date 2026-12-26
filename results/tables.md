
## Benchmark (mean of repeats; ± is standard deviation)

|config|nodes|orders|workload|clients|ops/s|p95 ms|p99 ms|errors|
|---|---|---|---|---|---|---|---|---|
|mongodb|1|10000|read|1|5204 ± 679|0.31|0.46|0|
|mongodb|1|10000|read|8|19491 ± 277|0.59|0.72|0|
|mongodb|1|10000|read|32|39040 ± 357|1.46|2.08|0|
|mongodb|1|10000|write|1|1052 ± 13|1.48|1.75|0|
|mongodb|1|10000|write|8|5555 ± 676|2.10|2.32|0|
|mongodb|1|10000|write|32|11141 ± 220|3.93|5.59|0|
|mongodb|1|10000|mixed_80_20|1|2953 ± 78|1.12|1.48|0|
|mongodb|1|10000|mixed_80_20|8|13143 ± 216|1.59|2.05|0|
|mongodb|1|10000|mixed_80_20|32|24146 ± 910|3.54|4.60|0|
|mongodb|1|10000|txn|1|674 ± 26|2.16|2.39|0|
|mongodb|1|10000|txn|8|3038 ± 209|3.17|3.65|0|
|mongodb|1|10000|txn|32|5302 ± 130|8.23|13.03|0|
|mongodb|1|100000|read|1|5820 ± 132|0.27|0.41|0|
|mongodb|1|100000|read|8|18625 ± 205|0.61|0.74|0|
|mongodb|1|100000|read|32|40646 ± 380|1.42|2.02|0|
|mongodb|1|100000|write|1|1018 ± 17|1.43|1.72|0|
|mongodb|1|100000|write|8|6618 ± 452|1.95|2.13|0|
|mongodb|1|100000|write|32|12351 ± 47|3.59|5.16|0|
|mongodb|1|100000|mixed_80_20|1|2806 ± 16|1.27|1.57|0|
|mongodb|1|100000|mixed_80_20|8|15783 ± 711|1.40|1.77|0|
|mongodb|1|100000|mixed_80_20|32|27709 ± 575|3.09|3.95|0|
|mongodb|1|100000|txn|1|559 ± 6|2.29|2.57|0|
|mongodb|1|100000|txn|8|3806 ± 198|2.70|3.25|0|
|mongodb|1|100000|txn|32|6664 ± 57|6.49|10.18|0|
|mongodb|3|10000|read|1|5525 ± 124|0.29|0.40|0|
|mongodb|3|10000|read|8|22490 ± 1702|0.50|0.61|0|
|mongodb|3|10000|read|32|44613 ± 409|1.33|1.81|0|
|mongodb|3|10000|write|1|814 ± 11|1.52|1.73|0|
|mongodb|3|10000|write|8|2954 ± 49|3.80|4.48|0|
|mongodb|3|10000|write|32|6664 ± 289|6.65|8.42|0|
|mongodb|3|10000|mixed_80_20|1|1993 ± 12|1.25|1.51|0|
|mongodb|3|10000|mixed_80_20|8|6772 ± 162|3.39|4.26|0|
|mongodb|3|10000|mixed_80_20|32|15737 ± 167|6.36|8.49|0|
|mongodb|3|10000|txn|1|511 ± 4|2.28|2.56|0|
|mongodb|3|10000|txn|8|1886 ± 12|5.49|6.56|0|
|mongodb|3|10000|txn|32|3985 ± 127|12.25|16.77|0|
|mongodb|3|100000|read|1|5452 ± 36|0.29|0.41|0|
|mongodb|3|100000|read|8|19333 ± 445|0.59|0.72|0|
|mongodb|3|100000|read|32|41381 ± 97|1.45|1.98|0|
|mongodb|3|100000|write|1|823 ± 6|1.52|1.71|0|
|mongodb|3|100000|write|8|3188 ± 5|3.56|4.21|0|
|mongodb|3|100000|write|32|7551 ± 275|5.85|7.64|0|
|mongodb|3|100000|mixed_80_20|1|2291 ± 12|1.08|1.30|0|
|mongodb|3|100000|mixed_80_20|8|8317 ± 32|2.79|3.55|0|
|mongodb|3|100000|mixed_80_20|32|17988 ± 316|5.60|7.43|0|
|mongodb|3|100000|txn|1|524 ± 7|2.23|2.47|0|
|mongodb|3|100000|txn|8|1816 ± 37|5.69|6.83|0|
|mongodb|3|100000|txn|32|3701 ± 106|13.16|17.93|0|
|mongodb_w1|3|10000|read|1|4807 ± 498|0.33|0.45|0|
|mongodb_w1|3|10000|read|8|16764 ± 2595|0.74|0.96|0|
|mongodb_w1|3|10000|read|32|35921 ± 999|1.91|3.33|0|
|mongodb_w1|3|10000|write|1|1278 ± 90|1.19|1.65|0|
|mongodb_w1|3|10000|write|8|7907 ± 792|1.78|2.61|0|
|mongodb_w1|3|10000|write|32|13109 ± 430|6.31|10.93|0|
|mongodb_w1|3|10000|mixed_80_20|1|2280 ± 129|0.67|0.86|0|
|mongodb_w1|3|10000|mixed_80_20|8|7996 ± 928|1.69|2.32|0|
|mongodb_w1|3|10000|mixed_80_20|32|14963 ± 581|5.58|10.08|0|
|mongodb_w1|3|10000|txn|1|404 ± 28|3.48|4.63|0|
|mongodb_w1|3|10000|txn|8|2047 ± 102|5.80|8.02|0|
|mongodb_w1|3|10000|txn|32|4148 ± 47|18.03|27.77|0|
|mongodb_w1|3|100000|read|1|3728 ± 124|0.44|0.56|0|
|mongodb_w1|3|100000|read|8|14469 ± 588|0.82|1.06|0|
|mongodb_w1|3|100000|read|32|36095 ± 1023|1.72|2.63|0|
|mongodb_w1|3|100000|write|1|1208 ± 107|1.16|1.42|0|
|mongodb_w1|3|100000|write|8|5760 ± 421|2.31|3.27|0|
|mongodb_w1|3|100000|write|32|9521 ± 280|7.96|13.66|0|
|mongodb_w1|3|100000|mixed_80_20|1|1410 ± 17|1.06|1.31|0|
|mongodb_w1|3|100000|mixed_80_20|8|6884 ± 168|1.92|2.58|0|
|mongodb_w1|3|100000|mixed_80_20|32|16449 ± 607|4.46|7.66|0|
|mongodb_w1|3|100000|txn|1|367 ± 41|3.59|4.22|0|
|mongodb_w1|3|100000|txn|8|1666 ± 48|7.26|11.00|0|
|mongodb_w1|3|100000|txn|32|3261 ± 127|20.17|32.95|0|
|cockroachdb|1|10000|read|1|1263 ± 171|1.30|1.66|0|
|cockroachdb|1|10000|read|8|8203 ± 1905|1.46|1.81|0|
|cockroachdb|1|10000|read|32|18273 ± 768|3.67|5.54|0|
|cockroachdb|1|10000|write|1|598 ± 165|3.10|4.04|0|
|cockroachdb|1|10000|write|8|2426 ± 158|4.65|5.69|0|
|cockroachdb|1|10000|write|32|4527 ± 255|10.62|15.36|0|
|cockroachdb|1|10000|mixed_80_20|1|1021 ± 93|2.18|3.01|0|
|cockroachdb|1|10000|mixed_80_20|8|4808 ± 124|3.67|4.60|0|
|cockroachdb|1|10000|mixed_80_20|32|9141 ± 1251|12.15|16.69|0|
|cockroachdb|1|10000|txn|1|296 ± 14|5.00|6.31|0|
|cockroachdb|1|10000|txn|8|1389 ± 69|7.46|9.40|0|
|cockroachdb|1|10000|txn|32|2373 ± 160|21.67|31.77|0|
|cockroachdb|1|100000|read|1|1940 ± 99|0.69|0.91|0|
|cockroachdb|1|100000|read|8|9128 ± 360|1.28|1.52|0|
|cockroachdb|1|100000|read|32|16945 ± 564|4.24|6.48|0|
|cockroachdb|1|100000|write|1|1017 ± 74|1.33|1.95|0|
|cockroachdb|1|100000|write|8|3889 ± 527|2.89|3.88|0|
|cockroachdb|1|100000|write|32|5607 ± 254|9.13|13.30|0|
|cockroachdb|1|100000|mixed_80_20|1|1773 ± 86|1.21|1.52|0|
|cockroachdb|1|100000|mixed_80_20|8|8483 ± 473|2.08|2.51|0|
|cockroachdb|1|100000|mixed_80_20|32|16127 ± 163|5.73|8.59|0|
|cockroachdb|1|100000|txn|1|451 ± 34|3.05|3.92|0|
|cockroachdb|1|100000|txn|8|1929 ± 51|5.19|6.85|0|
|cockroachdb|1|100000|txn|32|3083 ± 372|17.05|24.25|0|
|cockroachdb|3|10000|read|1|2171 ± 120|0.64|0.92|0|
|cockroachdb|3|10000|read|8|6677 ± 512|1.85|2.19|0|
|cockroachdb|3|10000|read|32|12841 ± 1724|4.95|6.67|0|
|cockroachdb|3|10000|write|1|360 ± 24|3.58|4.40|0|
|cockroachdb|3|10000|write|8|1884 ± 114|5.36|6.27|0|
|cockroachdb|3|10000|write|32|4264 ± 452|11.22|14.14|0|
|cockroachdb|3|10000|mixed_80_20|1|1114 ± 53|1.96|2.42|0|
|cockroachdb|3|10000|mixed_80_20|8|5079 ± 169|3.55|4.33|0|
|cockroachdb|3|10000|mixed_80_20|32|9327 ± 356|9.28|13.10|0|
|cockroachdb|3|10000|txn|1|219 ± 3|5.79|6.99|0|
|cockroachdb|3|10000|txn|8|1005 ± 24|10.12|12.51|0|
|cockroachdb|3|10000|txn|32|1575 ± 46|32.53|43.86|0|
|cockroachdb|3|100000|read|1|1402 ± 50|0.89|1.35|0|
|cockroachdb|3|100000|read|8|8589 ± 303|1.45|1.74|0|
|cockroachdb|3|100000|read|32|17625 ± 23|3.76|5.11|0|
|cockroachdb|3|100000|write|1|575 ± 5|2.26|3.01|0|
|cockroachdb|3|100000|write|8|3124 ± 67|3.50|4.05|0|
|cockroachdb|3|100000|write|32|4927 ± 971|11.02|14.54|0|
|cockroachdb|3|100000|mixed_80_20|1|1001 ± 12|2.09|2.43|0|
|cockroachdb|3|100000|mixed_80_20|8|5501 ± 138|3.43|4.08|0|
|cockroachdb|3|100000|mixed_80_20|32|10718 ± 104|8.48|12.36|0|
|cockroachdb|3|100000|txn|1|229 ± 10|5.42|6.54|0|
|cockroachdb|3|100000|txn|8|1164 ± 23|8.95|10.46|0|
|cockroachdb|3|100000|txn|32|1842 ± 146|29.62|39.51|0|

## Integrity: 500 buyers, 100 items (mean of repeats)

|config|mode|confirmed_sales|final_stock|oversold|lost_updates|retries|errors|
|---|---|---|---|---|---|---|---|
|mongodb|no_txn|500.0|68.0|400.0|468.0|0.0|0.0|
|mongodb|conditional|100.0|0.0|0.0|0.0|0.0|0.0|
|mongodb|txn|100.0|0.0|0.0|0.0|1828.0|0.0|
|mongodb_w1|no_txn|500.0|65.3|400.0|465.3|0.0|0.0|
|mongodb_w1|conditional|100.0|0.0|0.0|0.0|0.0|0.0|
|mongodb_w1|txn|100.0|0.0|0.0|0.0|1696.7|0.0|
|cockroachdb|no_txn|500.0|81.3|400.0|481.3|0.0|0.0|
|cockroachdb|conditional|100.0|0.0|0.0|0.0|0.0|0.0|
|cockroachdb|txn|100.0|0.0|0.0|0.0|989.3|0.0|

## Atomicity and constraints

|config|test|passed|
|---|---|---|
|mongodb|atomic_rollback|True|
|mongodb|negative_stock|True|
|mongodb|missing_field|True|
|mongodb|unknown_product|False|
|mongodb_w1|atomic_rollback|True|
|mongodb_w1|negative_stock|True|
|mongodb_w1|missing_field|True|
|mongodb_w1|unknown_product|False|
|cockroachdb|atomic_rollback|True|
|cockroachdb|negative_stock|True|
|cockroachdb|missing_field|True|
|cockroachdb|unknown_product|True|

## Access control

|db|user|operation|expected|actual|passed|
|---|---|---|---|---|---|
|mongodb|analyst|read_products|allow|allow|True|
|mongodb|analyst|read_orders|allow|allow|True|
|mongodb|analyst|insert_order|deny|deny|True|
|mongodb|analyst|update_stock|deny|deny|True|
|mongodb|analyst|delete_order|deny|deny|True|
|mongodb|analyst|drop_table|deny|deny|True|
|mongodb|clerk|read_products|allow|allow|True|
|mongodb|clerk|read_orders|deny|deny|True|
|mongodb|clerk|insert_order|allow|allow|True|
|mongodb|clerk|update_stock|allow|allow|True|
|mongodb|clerk|delete_order|deny|deny|True|
|mongodb|clerk|drop_table|deny|deny|True|
|mongodb|nobody|read_products|deny|deny|True|
|mongodb|nobody|read_orders|deny|deny|True|
|mongodb|nobody|insert_order|deny|deny|True|
|mongodb|nobody|update_stock|deny|deny|True|
|mongodb|nobody|delete_order|deny|deny|True|
|mongodb|nobody|drop_table|deny|deny|True|
|mongodb|wrong_password|read_products|deny|deny|True|
|mongodb|no_credentials|read_products|deny|deny|True|
|cockroachdb|analyst|read_products|allow|allow|True|
|cockroachdb|analyst|read_orders|allow|allow|True|
|cockroachdb|analyst|insert_order|deny|deny|True|
|cockroachdb|analyst|update_stock|deny|deny|True|
|cockroachdb|analyst|delete_order|deny|deny|True|
|cockroachdb|analyst|drop_table|deny|deny|True|
|cockroachdb|clerk|read_products|allow|allow|True|
|cockroachdb|clerk|read_orders|deny|deny|True|
|cockroachdb|clerk|insert_order|allow|allow|True|
|cockroachdb|clerk|update_stock|allow|allow|True|
|cockroachdb|clerk|delete_order|deny|deny|True|
|cockroachdb|clerk|drop_table|deny|deny|True|
|cockroachdb|nobody|read_products|deny|deny|True|
|cockroachdb|nobody|read_orders|deny|deny|True|
|cockroachdb|nobody|insert_order|deny|deny|True|
|cockroachdb|nobody|update_stock|deny|deny|True|
|cockroachdb|nobody|delete_order|deny|deny|True|
|cockroachdb|nobody|drop_table|deny|deny|True|
|cockroachdb|wrong_password|read_products|deny|deny|True|
|cockroachdb|no_credentials|read_products|deny|deny|True|

## Environment

|config|nodes|dataset|version|
|---|---|---|---|
|mongodb|1|10000|8.0.40|
|mongodb|1|100000|8.0.40|
|mongodb|3|10000|8.0.40|
|mongodb|3|100000|8.0.40|
|mongodb_w1|3|10000|8.0.40|
|mongodb_w1|3|100000|8.0.40|
|cockroachdb|1|10000|CockroachDB CCL v26.3.6 (x86_64-pc-linux-gnu, built 2026/11/11 12:27:44, go1.26.10)|
|cockroachdb|1|100000|CockroachDB CCL v26.3.6 (x86_64-pc-linux-gnu, built 2026/11/11 12:27:44, go1.26.10)|
|cockroachdb|3|10000|CockroachDB CCL v26.3.6 (x86_64-pc-linux-gnu, built 2026/11/11 12:27:44, go1.26.10)|
|cockroachdb|3|100000|CockroachDB CCL v26.3.6 (x86_64-pc-linux-gnu, built 2026/11/11 12:27:44, go1.26.10)|
