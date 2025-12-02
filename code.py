#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import os
import sys

# ============================
# تنظیم مسیر فایل‌ها (ویرایش کن در صورت لزوم)
# ============================
initial_path = r"D:\Codpython\MovieData1\Dataset.csv"
new_path     = r"D:\Codpython\MovieData1\dataset1.csv"
output_dir   = r"D:\Codpython\MovieData1"

# ============================
# تابع بررسی وجود فایل
# ============================
def ensure_file(path):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"فایل یافت نشد: {path}")
    return True

# ============================
# کمک‌کننده: نرمال‌سازی نام ستون‌ها
# این تابع نام ستون‌های پرکاربرد را به قالب دلخواه تبدیل می‌کند
# پذیرفته‌ها: user_id | userId   و  item_id | movieId
# ============================
def normalize_columns(df):
    col_map = {}
    cols = [c.lower() for c in df.columns]
    if "user_id" in df.columns:
        col_map["user_id"] = "user_id"
    elif "userid" in cols or "userId".lower() in cols:
        # پیدا کردن نام دقیق ستون (حساس به case)
        for c in df.columns:
            if c.lower() == "userid":
                col_map[c] = "user_id"
    elif "userId" in df.columns:
        col_map["userId"] = "user_id"

    if "item_id" in df.columns:
        col_map["item_id"] = "item_id"
    elif "movieid" in cols or "movieId".lower() in cols:
        for c in df.columns:
            if c.lower() == "movieid":
                col_map[c] = "item_id"
    elif "movieId" in df.columns:
        col_map["movieId"] = "item_id"

    # rating نام باید یکی باشد؛ معمولاً "rating"
    if "rating" not in df.columns and "score" in df.columns:
        col_map["score"] = "rating"
    # اعمال نقشه
    if col_map:
        df = df.rename(columns=col_map)
    return df

# ============================
# خواندن دیتاست‌ها با کنترل خطا
# ============================
try:
    ensure_file(initial_path)
    ensure_file(new_path)
except FileNotFoundError as e:
    print("❌", e)
    sys.exit(1)

try:
    df_initial = pd.read_csv(initial_path)
except Exception as e:
    print("❌ خطا در خواندن دیتاست اولیه:", e)
    sys.exit(1)

try:
    df_new = pd.read_csv(new_path)
except Exception as e:
    print("❌ خطا در خواندن دیتاست جدید:", e)
    sys.exit(1)

# نرمال‌سازی نام ستون‌ها در هر دو دیتافریم
df_initial = normalize_columns(df_initial)
df_new = normalize_columns(df_new)

# نمایش سرفصل کوتاه (preview)
print("\n--- پیش‌نمایش دیتاست اولیه ---")
print(df_initial.head().to_string(index=False))
print("\n--- پیش‌نمایش دیتاست جدید ---")
print(df_new.head().to_string(index=False))

# ============================
# پاک‌سازی دیتاست جدید: حذف فقط در ستون‌های کلیدی
# ============================
# ستون‌های کلیدی مورد انتظار
key_cols = []
for c in ("user_id", "item_id", "rating"):
    if c in df_new.columns:
        key_cols.append(c)

if not key_cols:
    print("⚠️ ستون‌های کلیدی (user_id/item_id/rating) در دیتاست جدید پیدا نشدند. نام ستون‌ها را بررسی کنید.")
    print("ستون‌های موجود:", df_new.columns.tolist())
    sys.exit(1)

# پیدا کردن سطرهایی که در هر یک از ستون‌های کلیدی NaN دارند
rows_with_nan = df_new[df_new[key_cols].isnull().any(axis=1)]
# حذف فقط سطرهای دارای NaN در ستون‌های کلیدی
df_cleaned = df_new.dropna(subset=key_cols)

removed_rows = df_new.loc[~df_new.index.isin(df_cleaned.index)]

print(f"\n✔ تعداد کل سطرها در دیتاست جدید: {len(df_new)}")
print(f"✔ سطرهایی که به‌خاطر مقادیر خالی در ستون‌های کلیدی حذف شدند: {len(removed_rows)} "
      f"({round(len(removed_rows)/len(df_new)*100, 2)}%)")

# ============================
# بررسی اینکه سطرهای حذف‌شده در دیتاست اولیه هم بودند یا خیر
# برای merge از ستون‌های مشترک بین removed_rows و df_initial استفاده می‌کنیم
# ============================
common_cols = [c for c in key_cols if c in df_initial.columns]
if common_cols:
    # برای اطمینان از مقایسه دقیق، فقط روی ستون‌های مشترک merge می‌کنیم
    common_removed = removed_rows.merge(df_initial[common_cols + [c for c in df_initial.columns if c not in common_cols]], on=common_cols, how="inner")
    # اگر تمایل داری می‌توانیم merge را فقط روی همان ستون‌های کلیدی انجام دهیم:
    # common_removed = removed_rows.merge(df_initial, on=common_cols, how="inner")
else:
    common_removed = pd.DataFrame()  # خالی

print(f"✔ تعداد سطرهای حذف‌شده که در دیتاست اولیه هم وجود داشتند: {len(common_removed)}")

# ============================
# محاسبات آماری روی دیتاست پاک‌شده (df_cleaned)
# ============================
if "rating" in df_cleaned.columns:
    mean_rating = df_cleaned["rating"].mean()
    min_rating = df_cleaned["rating"].min()
    max_rating = df_cleaned["rating"].max()
else:
    mean_rating = min_rating = max_rating = None

# تعداد کل کاربران، فیلم‌ها و ریتینگ‌ها
num_users = df_cleaned["user_id"].nunique() if "user_id" in df_cleaned.columns else None
num_items = df_cleaned["item_id"].nunique() if "item_id" in df_cleaned.columns else None
num_ratings = df_cleaned["rating"].count() if "rating" in df_cleaned.columns else None

# بیشترین کاربر فعال و فیلمی که بیشترین ریت را گرفته
top_user = df_cleaned["user_id"].value_counts().idxmax() if "user_id" in df_cleaned.columns and not df_cleaned["user_id"].isnull().all() else None
top_user_count = df_cleaned["user_id"].value_counts().max() if top_user is not None else None

top_item = df_cleaned["item_id"].value_counts().idxmax() if "item_id" in df_cleaned.columns and not df_cleaned["item_id"].isnull().all() else None
top_item_count = df_cleaned["item_id"].value_counts().max() if top_item is not None else None

# ============================
# چاپ نتایج در قالب جدول زیبا (اگر prettytable نصب باشد)
# ============================
try:
    from prettytable import PrettyTable
    table = PrettyTable()
    table.field_names = ["عنوان", "مقدار"]
    table.align["عنوان"] = "l"
    table.align["مقدار"] = "l"

    table.add_row(["تعداد کل کاربران", num_users])
    table.add_row(["تعداد کل فیلم‌ها", num_items])
    table.add_row(["تعداد کل ریتینگ‌ها", num_ratings])
    table.add_row(["میانگین امتیاز", round(mean_rating, 3) if mean_rating is not None else None])
    table.add_row(["حداقل امتیاز", min_rating])
    table.add_row(["حداکثر امتیاز", max_rating])
    table.add_row(["کاربری که بیشترین ریت را داده", top_user])
    table.add_row(["تعداد ریت‌های آن کاربر", top_user_count])
    table.add_row(["فیلمی که بیشترین ریت را گرفته", top_item])
    table.add_row(["تعداد ریت آن فیلم", top_item_count])

    print("\n===== خلاصه آمار (جدول) =====")
    print(table)

except Exception:
    # fallback به pandas اگر prettytable نصب نیست
    summary = pd.DataFrame({
        "عنوان": [
            "تعداد کل کاربران",
            "تعداد کل فیلم‌ها",
            "تعداد کل ریتینگ‌ها",
            "میانگین امتیاز",
            "حداقل امتیاز",
            "حداکثر امتیاز",
            "کاربری که بیشترین ریت را داده",
            "تعداد ریت‌های آن کاربر",
            "فیلمی که بیشترین ریت را گرفته",
            "تعداد ریت آن فیلم",
        ],
        "مقدار": [
            num_users,
            num_items,
            num_ratings,
            round(mean_rating, 3) if mean_rating is not None else None,
            min_rating,
            max_rating,
            top_user,
            top_user_count,
            top_item,
            top_item_count,
        ]
    })
    print("\n===== خلاصه آمار =====")
    print(summary.to_string(index=False))

# ============================
# ذخیره خروجی‌ها در فایل
# ============================
os.makedirs(output_dir, exist_ok=True)

output_cleaned = os.path.join(output_dir, "Dataset_Cleaned.csv")
output_removed = os.path.join(output_dir, "Removed_Rows.csv")
output_common  = os.path.join(output_dir, "Common_Removed.csv")

if not df_cleaned.empty:
    df_cleaned.to_csv(output_cleaned, index=False)
else:
    # اگر دیتافریم پاک‌شده خالی است، یک فایل با سرستون‌ها بساز
    df_new.head(0).to_csv(output_cleaned, index=False)

removed_rows.to_csv(output_removed, index=False)
common_removed.to_csv(output_common, index=False)

print("\n✔ فایل‌ها ذخیره شدند:")
print(" -", output_cleaned)
print(" -", output_removed)
print(" -", output_common)

# ============================
# پایان
# ============================
