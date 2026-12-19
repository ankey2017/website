# 官网网页埋点上报接口文档

林子软件库 LinziHub 官网埋点模块：**官网网页上报**（`source=web`）与原有**软件客户端监测上报**（`source=app`，接口 `/api/report/**`）完全隔离，互不影响。

- 上报接口：`POST /api/web/track`
- 鉴权：无需签名、无需密钥（官网前端不便保存密钥），依靠 **IP 限流 + 访客限流 + 短时重复请求过滤** 防刷
- 数据表：`web_event_log`（`source` 固定为 `web`）
- 后台查看：仅超级管理员（`SUPER_ADMIN`）、运营管理员（`OPERATOR` 运营查看员）可见「官网访问统计」菜单，权限标识 `monitor:web`，查看操作写入平台操作日志

---

## 一、事件类型

| eventType | 含义 | 触发时机 |
| --- | --- | --- |
| `page_view` | 页面打开 | 官网页面加载完成 |
| `download_click` | 点击下载按钮 | 用户点击官网下载按钮 |
| `purchase_click` | 点击购买授权按钮 | 用户点击购买/购买授权按钮 |

未知事件类型返回 `code=400` 并拒绝入库。

## 二、请求字段

`Content-Type: application/json; charset=UTF-8`

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `eventType` | string | 是 | `page_view` / `download_click` / `purchase_click` |
| `pageUrl` | string | 是 | 页面地址，仅支持 `http://` 或 `https://`，最长 1024 |
| `productCode` | string | 否 | 软件标识（产品编码），如 `carepilot`，最长 64 |
| `browserInfo` | string | 否 | 浏览器信息，如 `Chrome 126 / Windows`，最长 255 |
| `deviceInfo` | string | 否 | 设备信息，如 `desktop / 1920x1080 / zh-CN`，最长 255 |
| `visitTime` | string | 否 | 访问时间，兼容 `yyyy-MM-dd HH:mm:ss`、ISO8601（如 `new Date().toISOString()`）、13 位毫秒时间戳；缺省/非法/明显异常时使用服务端时间 |
| `visitorId` | string | 否 | 匿名访客标识（前端 `localStorage` UUID，最长 64）；缺省时服务端按 `IP + User-Agent` 生成 |
| `userAgent` | string | 否 | 浏览器 User-Agent，缺省时取请求头 |

> IP 由服务端从请求连接获取（不信任客户端传入）；`source` 由服务端强制写入 `web`，客户端无需且无法覆盖。

## 三、响应

统一返回结构：

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "accepted": true,
    "deduplicated": false,
    "source": "web",
    "eventType": "page_view",
    "visitorId": "7f1c2f0e-...",
    "visitTime": "2026-12-17 10:20:30"
  }
}
```

| code | 说明 |
| --- | --- |
| 200 | 已受理入库；`deduplicated=true` 表示短时间内的重复请求已被过滤（不重复入库） |
| 400 | 参数错误：事件内容为空、事件类型无效、页面地址缺失或格式错误 |
| 429 | 触发限流：IP 或访客上报过于频繁，稍后重试（默认单 IP 120 次/分钟，单访客 60 次/分钟，可通过 `linzihub.web.*` 配置） |

## 四、防刷策略（默认值）

- **IP 限流**：单 IP 每分钟最多 120 条（`linzihub.web.ip-rate-limit-per-minute`）
- **访客限流**：单 `visitorId` 每分钟最多 60 条（`linzihub.web.visitor-rate-limit-per-minute`）
- **短时去重**：同一 `IP + visitorId + eventType + pageUrl` 在 3 秒内重复上报只入库 1 条（`linzihub.web.dedupe-seconds`）
- **内容校验与截断**：事件类型白名单、URL 协议白名单、字段长度上限、去除控制字符
- **时间约束**：`visitTime` 早于当前时间 30 天或晚于当前时间 10 分钟时回退为服务端当前时间

## 五、官网页面引入示例

可直接引入示例脚本 `docs/linzihub-web-track.js`，在页面中声明上报地址与软件标识：

```html
<script>
  window.LinziHubTrackConfig = {
    endpoint: 'https://linzihub.example.com/api/web/track',
    productCode: 'carepilot'
  }
</script>
<script src="/js/linzihub-web-track.js" defer></script>

<!-- 下载 / 购买按钮：自动绑定点击埋点 -->
<a href="/download/carepilot-setup.exe" data-track="download">立即下载</a>
<button data-track="purchase">购买授权</button>

<!-- 指定软件标识（多软件共用脚本时） -->
<button data-track="purchase" data-product-code="carepilot">购买授权</button>
```

脚本行为：

1. 页面加载后上报一次 `page_view`（`productCode` 取 `data-product-code`、`<meta name="linzihub-product" content="...">` 或 `LinziHubTrackConfig.productCode`）。
2. 点击带 `data-track="download"`（兼容 `#download-btn` / `.js-download`）的元素上报 `download_click`；点击带 `data-track="purchase"`（兼容 `#purchase-btn` / `.js-purchase`）的元素上报 `purchase_click`。
3. 访客标识保存在 `localStorage`（键 `linzihub_visitor_id`），浏览器信息与设备信息自动采集。
4. 使用 `navigator.sendBeacon` 或 `fetch(..., { keepalive: true })` 异步发送，不阻塞页面跳转；上报失败静默忽略。

手动上报方式：

```js
// 手动触发任意埋点
window.LinziHubTrack.track('download_click', { productCode: 'carepilot' })
```

使用 `fetch` 直接调用：

```js
fetch('https://linzihub.example.com/api/web/track', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  keepalive: true,
  body: JSON.stringify({
    eventType: 'page_view',
    pageUrl: location.href,
    productCode: 'carepilot',
    browserInfo: 'Chrome 126 / Windows',
    deviceInfo: 'desktop / 1920x1080 / zh-CN',
    visitTime: new Date().toISOString(),
    visitorId: localStorage.getItem('linzihub_visitor_id') || ''
  })
})
```

## 六、后台统计接口

后台页面「官网访问统计」对应接口（均需登录 JWT，且账号角色具备 `monitor:web` 权限）：

| 接口 | 说明 |
| --- | --- |
| `GET /api/web/stats/overview?startDate=&endDate=&productCode=` | 总访问量（页面打开 PV）、独立访客（UV）、下载点击次数、购买按钮点击次数；默认最近 30 天 |
| `GET /api/web/stats/trend?granularity=day|week|month&startDate=&endDate=&productCode=` | 按日 / 按周（周一为周期起点）/ 按月趋势数据 |
| `GET /api/web/stats/list?page=&size=&startDate=&endDate=&productCode=` | 官网埋点明细分页列表，支持按软件与时间范围筛选 |
