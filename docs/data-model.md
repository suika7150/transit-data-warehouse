# 資料模型

## 專案範圍

分析公共運輸班次與站點準點狀況。

## 資料表與欄位

### Route（路線方向）

一筆資料代表一條路線的一個行駛方向，例如 307 路去程。

| 欄位          | 說明                       |
| ------------- | -------------------------- |
| ROUTE_ID      | 主鍵                       |
| ROUTE_NO      | 路線編號，例如 307、紅12   |
| ROUTE_NAME    | 路線名稱                   |
| OPERATOR_NAME | 營運業者名稱               |
| DIRECTION     | 行駛方向，例如去程、返程   |
| IS_ACTIVE     | 路線方向是否營運中預設為 1 |

### Stop（站點）

一筆資料代表一個站點。

| 欄位      | 說明           |
| --------- | -------------- |
| StopID    | 站點代碼，主鍵 |
| StopName  | 站點名稱       |
| Address   | 地址           |
| District  | 行政區         |
| Latitude  | 緯度           |
| Longitude | 經度           |
| IsActive  | 站點是否啟用   |

### RouteStop（路線停靠站）

一筆資料代表某條路線上的一個停靠位置。

| 欄位         | 說明                       |
| ------------ | -------------------------- |
| RouteID      | 路線代碼，外鍵，參照 Route |
| StopID       | 站點代碼，外鍵，參照 Stop  |
| StopSequence | 該站在路線上的順序         |
| Direction    | 行駛方向                   |

### Trip（班次）

一筆資料代表某條路線在特定營運日的一個班次。

| 欄位               | 說明                       |
| ------------------ | -------------------------- |
| TripID             | 班次代碼，主鍵             |
| RouteID            | 路線代碼，外鍵，參照 Route |
| ServiceDate        | 營運日期                   |
| Direction          | 行駛方向                   |
| ScheduledStartTime | 預定發車時間               |
| VehicleType        | 車型                       |
| TripStatus         | 班次狀態                   |

### StopTime（班次停靠紀錄）

一筆資料代表某班次在某站的一次停靠。

| 欄位                   | 說明                      |
| ---------------------- | ------------------------- |
| TripID                 | 班次代碼，外鍵，參照 Trip |
| StopID                 | 站點代碼，外鍵，參照 Stop |
| StopSequence           | 該站在此班次中的順序      |
| ScheduledArrivalTime   | 預定到站時間              |
| ActualArrivalTime      | 實際到站時間              |
| ScheduledDepartureTime | 預定離站時間              |
| ActualDepartureTime    | 實際離站時間              |
| IsCancelled            | 此站停靠是否取消          |

## 資料表關係

- 一條路線可以有多筆 RouteStop 紀錄。
- 一個站點可以出現在多筆 RouteStop 紀錄中。
- Route 和 Stop 透過 RouteStop 建立多對多關係。
- 一條路線可以有多個班次。
- 一個班次可以有多筆 StopTime 紀錄。
- 一個站點可以出現在多筆 StopTime 紀錄中。
