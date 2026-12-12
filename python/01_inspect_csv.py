import csv
from pathlib import Path
from collections import Counter

# __file__ 是目前這支 Python 檔案的位置。
# resolve() 取得完整路徑；parents[1] 往上兩層會到專案根目錄。
PROJECT_ROOT = Path(__file__).resolve().parents[1] 


RAW_DIR = PROJECT_ROOT / "data" / "raw" 
ROUTE_FILE = RAW_DIR / "公車路線清單.csv"
STOP_FILE = RAW_DIR / "公車站位資訊.csv"

def read_csv(path):
    """讀取 CSV，並將每一列轉成一個字典。"""
    # with 會在讀取完成後自動關閉檔案。
    # utf-8-sig 可以處理 UTF-8 BOM，避免第一個欄位名稱多出隱藏字元。
    # newline="" 是 Python csv 模組建議的讀檔方式。
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        # DictReader 會把第一列當作欄位名稱。
        # 回傳結果像是：
        # {"id": "10511", "namezh": "639", ...}
        return list(csv.DictReader(file))


# 讀取CSV。
routes = read_csv(ROUTE_FILE)
stop_rows = read_csv(STOP_FILE)


# 從路線清單取出來源路線 ID。
# set 自動去除重複值；strip() 去掉字串前後空白。
route_source_ids = {
    row["id"].strip()
    for row in routes
    if row["id"].strip()  # 忽略 id 空白的列
}


# 從站位資料取出出現過的來源路線 ID。
stop_route_ids = {
    row["routeid"].strip()
    for row in stop_rows
    if row["routeid"].strip()  # 忽略 routeid 空白的列
}


# 找出站位資料裡所有不同的 goback 值，再排序。
# 先看來源資料使用哪些代碼，之後再決定如何轉成「去程／返程」。
directions = sorted({
    row["goback"].strip()
    for row in stop_rows
    if row["goback"].strip()
})


# 把來源的 seqno 文字轉成整數，方便找最小與最大站序。
# CSV 讀進來的欄位通常都是字串，所以需要 int() 轉型。
sequences = [
    int(row["seqno"])
    for row in stop_rows
    if row["seqno"].strip()  # 略過空白站序
]

# 計算每個來源站位代碼出現在 CSV 的幾列
location_counts = Counter(
    row["stoplocationid"].strip()
    for row in stop_rows
    if row["stoplocationid"].strip()
)

# 只保留出現超過一次的站位代碼
repeated_locations = {
    location_id: count
    for location_id, count in location_counts.items()
    if count > 1
}

# 取出重複次數最多的前 10 個站位代碼
top_10 = sorted(
    repeated_locations.items(),
    key=lambda item: item[1],
    reverse=True
)[:10]

# 檢查同一來源站牌 ID 是否出現不同的站名、地址或座標。
# 一個來源站牌可能出現在多條路線的資料列中；
# 如果它的站牌資訊不一樣，就先記下來，之後人工檢查。
stop_profiles = {}

for row in stop_rows:
    source_stop_id = row["id"].strip()

    # 把用來比較站牌資料的欄位組成 tuple。
    # tuple 可以當作 set 的元素，用來去除相同的資料組合。
    profile = (
        row["namezh"].strip(),
        row["address"].strip(),
        row["latitude"].strip(),
        row["longitude"].strip(),
    )

    # setdefault：
    # 若這個 ID 還沒出現在字典，就先建立一個空集合；
    # 再把這列的站牌資訊組合放進集合。
    stop_profiles.setdefault(source_stop_id, set()).add(profile)


# 找出同一站牌 ID 對應到多種資料組合的情況。
# 正常來說，一個 ID 應該只有一種站名、地址和座標組合。
conflicting_stops = {
    source_stop_id: profiles
    for source_stop_id, profiles in stop_profiles.items()
    if len(profiles) > 1
}


print(f"路線清單筆數：{len(routes)}")
print(f"站位資料筆數：{len(stop_rows)}")
print(f"不同來源站牌 ID 數量：{len(stop_profiles)}")
print(f"goback 來源值：{directions}")
print(f"不同 stoplocationid 數量：{len(location_counts)}")
print(f"重複出現的 stoplocationid 數量：{len(repeated_locations)}")
print(f"重複次數最多的前 10 個：{top_10}")


# 若沒有有效站序，就不要呼叫 min() 和 max()，避免噴錯。
if sequences:
    print(f"seqno 範圍：{min(sequences)} 到 {max(sequences)}")
else:
    print("seqno 範圍：沒有有效資料")

print(f"站牌資料有名稱、地址或座標差異的 ID 數：{len(conflicting_stops)}")

# 集合相減：列出「站位資料有，但路線清單沒有」的 routeid。
missing_route_ids = stop_route_ids - route_source_ids
print(f"站位資料中找不到路線清單對應的 routeid 數：{len(missing_route_ids)}")