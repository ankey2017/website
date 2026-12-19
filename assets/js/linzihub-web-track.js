/**
 * 林子软件库 LinziHub 官网网页埋点脚本（无签名上报）
 *
 * 服务器地址统一写在下面的 SERVER_BASE，换环境（本地测试 / 线上）只改这一处。
 *
 * 引入方式（页面只需声明当前页面的软件标识，不写就只报页面浏览）：
 * <script>
 *   window.LinziHubTrackConfig = { productCode: 'carepilot' }
 * </script>
 * <script src="/assets/js/linzihub-web-track.js" defer></script>
 *
 * 若个别页面需要临时覆盖上报地址，仍可在页面配置里写 endpoint，会以页面配置为准。
 *
 * 按钮绑定：
 * <a href="/download/xxx.exe" data-track="download">立即下载</a>
 * <button data-track="purchase">购买授权</button>
 * 也可用 data-product-code="carepilot" 为单个按钮覆盖软件标识。
 *
 * 兼容：未显式写 data-track 的 .btn-download / .btn-buy 也会按下载 / 购买自动识别，
 * 并自动取当前页面的 productCode（配置文件或 <meta name="linzihub-product">）。
 */
(function () {
  'use strict'

  if (window.LinziHubTrack) return

  /* ===== 服务器地址：换环境只改这一行 ===== */
  var SERVER_BASE = 'https://linzi.net.cn:1030'

  var DEFAULT_CONFIG = {
    endpoint: SERVER_BASE + '/api/web/track',
    productCode: '',
    visitorKey: 'linzihub_visitor_id'
  }
  var config = Object.assign({}, DEFAULT_CONFIG, window.LinziHubTrackConfig || {})

  function getVisitorId() {
    try {
      var id = localStorage.getItem(config.visitorKey)
      if (!id) {
        if (window.crypto && crypto.randomUUID) {
          id = crypto.randomUUID()
        } else {
          id = 'v-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10)
        }
        localStorage.setItem(config.visitorKey, id)
      }
      return id
    } catch (e) {
      return ''
    }
  }

  function detectBrowserInfo() {
    var ua = navigator.userAgent || ''
    var name = 'Unknown'
    if (/Edg\//.test(ua)) name = 'Edge'
    else if (/Chrome\//.test(ua) && !/Edg\//.test(ua)) name = 'Chrome'
    else if (/Firefox\//.test(ua)) name = 'Firefox'
    else if (/Safari\//.test(ua) && !/Chrome\//.test(ua)) name = 'Safari'
    var versionMatch = ua.match(/(?:Chrome|Edg|Firefox|Version)\/([\d.]+)/)
    var version = versionMatch ? versionMatch[1] : ''
    var os = 'Unknown OS'
    if (/Windows NT 10/.test(ua)) os = 'Windows 10/11'
    else if (/Windows/.test(ua)) os = 'Windows'
    else if (/Android/.test(ua)) os = 'Android'
    else if (/iPhone|iPad|iPod/.test(ua)) os = 'iOS'
    else if (/Mac OS X/.test(ua)) os = 'macOS'
    else if (/Linux/.test(ua)) os = 'Linux'
    return (name + (version ? ' ' + version : '') + ' / ' + os).slice(0, 255)
  }

  function detectDeviceInfo() {
    var width = window.screen ? window.screen.width : 0
    var height = window.screen ? window.screen.height : 0
    var type = /Mobile|Android|iPhone|iPad|iPod/i.test(navigator.userAgent || '') ? 'mobile' : 'desktop'
    var lang = navigator.language || ''
    return (type + ' / ' + width + 'x' + height + ' / ' + lang).slice(0, 255)
  }

  function pad(n) {
    return n < 10 ? '0' + n : '' + n
  }

  function formatTime(date) {
    return date.getFullYear() + '-' + pad(date.getMonth() + 1) + '-' + pad(date.getDate()) + ' ' +
      pad(date.getHours()) + ':' + pad(date.getMinutes()) + ':' + pad(date.getSeconds())
  }

  function resolveProductCode(el) {
    if (el && el.getAttribute) {
      var attr = el.getAttribute('data-product-code')
      if (attr) return attr
    }
    var meta = document.querySelector('meta[name="linzihub-product"]')
    if (meta && meta.content) return meta.content
    return config.productCode || ''
  }

  function send(payload) {
    var body = JSON.stringify(payload)
    // 优先 fetch keepalive：能正确带 application/json 请求头，且页面跳转后请求仍会继续
    try {
      if (window.fetch) {
        fetch(config.endpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json; charset=UTF-8' },
          keepalive: true,
          credentials: 'omit',
          body: body
        }).catch(function () {})
        return
      }
    } catch (e) {
      // 继续走 sendBeacon 兜底
    }
    try {
      if (navigator.sendBeacon) {
        var blob = new Blob([body], { type: 'application/json; charset=UTF-8' })
        navigator.sendBeacon(config.endpoint, blob)
      }
    } catch (e) {
      // 上报失败静默忽略，不影响官网页面功能
    }
  }

  function track(eventType, options) {
    options = options || {}
    var el = options.element || null
    var productCode = (options.productCode || resolveProductCode(el) || '').slice(0, 64)
    var payload = {
      eventType: eventType,
      pageUrl: (options.pageUrl || window.location.href || '').slice(0, 1024),
      browserInfo: options.browserInfo || detectBrowserInfo(),
      deviceInfo: options.deviceInfo || detectDeviceInfo(),
      visitTime: options.visitTime || formatTime(new Date()),
      visitorId: options.visitorId || getVisitorId(),
      userAgent: (navigator.userAgent || '').slice(0, 512)
    }
    if (productCode) payload.productCode = productCode
    send(payload)
    return payload
  }

  function findClosest(target, selector) {
    if (!target || !target.closest) return null
    return target.closest(selector)
  }

  function bindClickTracking() {
    document.addEventListener('click', function (event) {
      var target = event.target
      if (!target) return
      var downloadEl = findClosest(target, '[data-track="download"], #download-btn, .js-download, .btn-download')
      if (downloadEl) {
        track('download_click', { element: downloadEl })
        return
      }
      var purchaseEl = findClosest(target, '[data-track="purchase"], #purchase-btn, .js-purchase, .btn-buy')
      if (purchaseEl) {
        track('purchase_click', { element: purchaseEl })
      }
    }, true)
  }

  function init() {
    bindClickTracking()
    track('page_view')
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init)
  } else {
    init()
  }

  window.LinziHubTrack = { track: track, config: config }
})()
