/* ===========================================================
   storage.js —— 学习进度 / 偏好 / 导入题库 的本地持久化
   仅使用 localStorage，无后端、无网络请求，file:// 下可用。
   =========================================================== */
(function () {
  'use strict';

  var K_RECORD = 'ky_politics_record_v1';
  var K_BANK   = 'ky_politics_imported_bank_v1';
  var K_PREFS  = 'ky_politics_prefs_v1';

  function read(key, fallback) {
    try {
      var s = localStorage.getItem(key);
      if (!s) return fallback;
      return JSON.parse(s);
    } catch (e) {
      console.warn('读取本地数据失败:', key, e);
      return fallback;
    }
  }
  function write(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)); return true; }
    catch (e) { console.warn('保存本地数据失败:', key, e); return false; }
  }
  function blankRecord() {
    return { version: 1, updated: '', answers: {}, paper: 1, current: 1 };
  }

  var Storage = {
    /* ---- 答题记录 ---- */
    loadRecord: function () {
      var r = read(K_RECORD, null);
      if (!r || typeof r !== 'object' || !r.answers) return blankRecord();
      if (!r.answers || typeof r.answers !== 'object') r.answers = {};
      return r;
    },
    saveRecord: function (rec) {
      rec.updated = new Date().toISOString();
      return write(K_RECORD, rec);
    },
    resetPaper: function (rec, paperNo) {
      var prefix = 'p' + paperNo + '-';
      Object.keys(rec.answers).forEach(function (k) {
        if (k.indexOf(prefix) === 0) delete rec.answers[k];
      });
      rec.updated = new Date().toISOString();
      write(K_RECORD, rec);
    },
    exportRecord: function () {
      return JSON.stringify({
        type: 'ky-politics-record', version: 1,
        exportedAt: new Date().toISOString(),
        record: this.loadRecord()
      }, null, 2);
    },
    importRecord: function (text) {
      var d = JSON.parse(text);
      var rec = d && d.record ? d.record : d;
      if (!rec || typeof rec !== 'object' || !rec.answers) throw new Error('不是有效的学习记录文件');
      if (!rec.answers || typeof rec.answers !== 'object') throw new Error('记录结构不正确');
      this.saveRecord(rec);
      return rec;
    },

    /* ---- 导入题库 ---- */
    loadImportedBank: function () {
      var a = read(K_BANK, []);
      return Array.isArray(a) ? a : [];
    },
    saveImportedBank: function (arr) { return write(K_BANK, arr); },
    clearImportedBank: function () { try { localStorage.removeItem(K_BANK); } catch (e) {} },

    /* ---- 界面偏好 ---- */
    loadPrefs: function () {
      return read(K_PREFS, { theme: 'light', font: 'normal', view: 'all', mode: 'sequential' });
    },
    savePrefs: function (p) { return write(K_PREFS, p); }
  };

  window.Storage = Storage;
})();
