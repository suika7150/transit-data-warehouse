# 資料模型

## 專案範圍

第一階段使用新北市公車路線與站位 CSV，建立路線、站點及路線停靠站資料。
後續取得合適的班次或到站資料後，再擴充班次與準點分析。

## 來源欄位對照

| 來源檔案         | 來源欄位                   | 目標欄位或處理方式                           |
| ---------------- | -------------------------- | -------------------------------------------- |
| 公車路線清單.csv | id                         | ROUTE.SOURCE_ROUTE_ID，來源路線代碼          |
| 公車路線清單.csv | namezh                     | ROUTE.ROUTE_NO，路線顯示編號，例如 639、藍38 |
| 公車路線清單.csv | providername               | ROUTE.OPERATOR_NAME，營運業者名稱            |
| 公車路線清單.csv | departurezh、destinationzh | 組合成 ROUTE_NAME，例如「起站－訖站」        |
| 公車站位資訊.csv | id                         | STOP.SOURCE_STOP_ID，來源站牌代碼            |
| 公車站位資訊.csv | namezh                     | STOP.STOP_NAME，站點名稱                     |
| 公車站位資訊.csv | address                    | STOP.ADDRESS，站點地址                       |
| 公車站位資訊.csv | latitude、longitude        | STOP.LATITUDE、STOP.LONGITUDE                |
| 公車站位資訊.csv | routeid                    | 用來對應來源路線代碼                         |
| 公車站位資訊.csv | goback                     | 轉換成 ROUTE.DIRECTION，例如去程、返程       |
| 公車站位資訊.csv | seqno                      | 加 1 後寫入 ROUTE_STOP.STOP_SEQUENCE         |

`ROUTE_ID` 和 `STOP_ID` 是資料庫自動產生的內部 ID，不直接取自 CSV。
`IS_ACTIVE` 目前不是來源欄位；第一階段新增資料時使用預設值 1。

## 已建立資料表

### ROUTE（路線方向）

一筆資料代表一條路線的一個行駛方向，例如 307 路去程。

| 欄位            | 說明                                 |
| --------------- | ------------------------------------ |
| ROUTE_ID        | 資料庫自動產生的主鍵                 |
| SOURCE_ROUTE_ID | 來源資料中的路線代碼                 |
| ROUTE_NO        | 來源資料中的路線編號，例如 307、紅12 |
| ROUTE_NAME      | 路線名稱                             |
| OPERATOR_NAME   | 營運業者名稱                         |
| DIRECTION       | 行駛方向，例如去程、返程             |
| IS_ACTIVE       | 路線方向是否營運中；新增時預設為 1   |

### STOP（站點）

一筆資料代表一個站點。

| 欄位           | 說明                                       |
| -------------- | ------------------------------------------ |
| STOP_ID        | 資料庫自動產生的主鍵                       |
| SOURCE_STOP_ID | 來源資料中的站牌代碼                       |
| STOP_NAME      | 站點名稱                                   |
| ADDRESS        | 站點地址                                   |
| DISTRICT       | 行政區，可為空值                           |
| LATITUDE       | 緯度，可為空值；若有值，範圍為 -90 至 90   |
| LONGITUDE      | 經度，可為空值；若有值，範圍為 -180 至 180 |
| IS_ACTIVE      | 站點是否啟用；新增時預設為 1               |

### ROUTE_STOP（路線停靠站）

一筆資料代表某個路線方向上的一個停靠位置。行駛方向由 `ROUTE_ID` 對應的 `ROUTE` 資料決定。

| 欄位          | 說明                                           |
| ------------- | ---------------------------------------------- |
| ROUTE_ID      | 路線資料的內部 ID，外鍵，參照 `ROUTE.ROUTE_ID` |
| STOP_ID       | 站點資料的內部 ID，外鍵，參照 `STOP.STOP_ID`   |
| STOP_SEQUENCE | 該站在此路線方向上的順序，從 1 開始            |

## 規劃中資料表

### TRIP（班次）

一筆資料代表某個路線方向在特定營運日的一個班次。行駛方向由 `ROUTE_ID` 對應的 `ROUTE` 資料決定。

| 欄位                 | 說明                                           |
| -------------------- | ---------------------------------------------- |
| TRIP_ID              | 班次主鍵                                       |
| ROUTE_ID             | 路線資料的內部 ID，外鍵，參照 `ROUTE.ROUTE_ID` |
| SERVICE_DATE         | 營運日期                                       |
| SCHEDULED_START_TIME | 預定發車時間                                   |
| VEHICLE_TYPE         | 車型                                           |
| TRIP_STATUS          | 班次狀態                                       |

### STOP_TIME（班次停靠紀錄）

一筆資料代表某班次在某站的一次停靠。

| 欄位                     | 說明                                         |
| ------------------------ | -------------------------------------------- |
| TRIP_ID                  | 班次 ID，外鍵，參照 `TRIP.TRIP_ID`           |
| STOP_ID                  | 站點資料的內部 ID，外鍵，參照 `STOP.STOP_ID` |
| STOP_SEQUENCE            | 該站在此班次中的順序                         |
| SCHEDULED_ARRIVAL_TIME   | 預定到站時間                                 |
| ACTUAL_ARRIVAL_TIME      | 實際到站時間                                 |
| SCHEDULED_DEPARTURE_TIME | 預定離站時間                                 |
| ACTUAL_DEPARTURE_TIME    | 實際離站時間                                 |
| IS_CANCELLED             | 此站停靠是否取消                             |

## 資料表關係

- 一筆 `ROUTE` 可以對應多筆 `ROUTE_STOP`；一筆 `STOP` 也可以對應多筆 `ROUTE_STOP`。因此 `ROUTE` 和 `STOP` 透過 `ROUTE_STOP` 建立多對多關係。
- 一筆 `ROUTE` 可以對應多筆 `TRIP`。
- 一筆 `TRIP` 可以對應多筆 `STOP_TIME`。
- 一筆 `STOP` 可以出現在多筆 `STOP_TIME` 中。
