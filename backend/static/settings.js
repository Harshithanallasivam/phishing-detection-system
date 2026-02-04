// load saved settings
document.addEventListener("DOMContentLoaded", () => {

  const themeToggle = document.getElementById("themeToggle");
  const warningToggle = document.getElementById("warningToggle");
  const analysisToggle = document.getElementById("analysisToggle");
  const languageSelect = document.getElementById("languageSelect");

  // restore
  themeToggle.checked = localStorage.getItem("theme") === "dark";
  warningToggle.checked = localStorage.getItem("warnPopups") === "1";
  analysisToggle.checked = localStorage.getItem("showExtended") === "1";
  languageSelect.value = localStorage.getItem("lang") || "en";

  // listeners
  themeToggle.addEventListener("change", () => {
    localStorage.setItem("theme", themeToggle.checked ? "dark" : "light");
    location.reload();
  });

  warningToggle.addEventListener("change", () => {
    localStorage.setItem("warnPopups", warningToggle.checked ? "1" : "0");
  });

  analysisToggle.addEventListener("change", () => {
    localStorage.setItem("showExtended", analysisToggle.checked ? "1" : "0");
  });

  languageSelect.addEventListener("change", () => {
    localStorage.setItem("lang", languageSelect.value);
    location.reload();
  });
});
