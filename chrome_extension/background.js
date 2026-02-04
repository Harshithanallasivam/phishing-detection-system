chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === "complete" && tab.url && tab.url.startsWith("http")) {
    chrome.tabs.sendMessage(
      tabId,
      { type: "PAGE_LOADED", url: tab.url },
      () => {
        if (chrome.runtime.lastError) {
          // Ignore error — content script may not exist on this page
          console.warn("PhishNet: content script not available on this page");
        }
      }
    );
  }
});
