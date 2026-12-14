const appState = {
  activeTab: "dpd", // 'dpd' or 'bd'
  dpd: {
    searchTerm: "",
    resultsHTML: "",
    // Contents of hidden panels, keyed by panel id, built only when opened.
    panels: {},
  },
  bd: {
    searchTerm1: "",
    searchTerm2: "",
    searchOption: "regex",
    resultsHTML: "",
  },
  tt: {
    searchTerm: "",
    language: "Pāḷi",
    books: ["all"],
    resultsHTML: "",
  },
  // The Database Query tab keeps its own state, in db_query.js
  dq: {},
  history: [], // An array of state snapshots
  historyIndex: -1, // Current position in the history stack
  // History panel entries - simpler list of search terms for persistence
  historyPanelEntries: [], // Array of search terms for the history panel
  searchIndex: [], // Sorted array of "ascii|unicode1|unicode2" strings
};

// History contains navigation identity only. Accept legacy broad snapshots by
// reading the same allowlist; never copy cached HTML or the autocomplete index.
function navigationState(source = appState) {
  const text = (value, fallback = "") => typeof value === "string" ? value : fallback;
  // Whether a tab showed results, so Back can refetch them when it is opened.
  // A tab still waiting to refetch counts, so repeated Back/Forward keeps it.
  const hadResults = tab => tab?.hasResults === true || tab?.needsRefetch === true ||
    text(tab?.resultsHTML) !== "";
  const books = Array.isArray(source?.tt?.books)
    ? source.tt.books.filter(book => typeof book === "string") : ["all"];
  return {
    version: 1,
    activeTab: ["dpd", "bd", "tt", "dq"].includes(source?.activeTab) ? source.activeTab : "dpd",
    dpd: {
      searchTerm: text(source?.dpd?.searchTerm),
      hasResults: hadResults(source?.dpd),
    },
    bd: {
      searchTerm1: text(source?.bd?.searchTerm1),
      searchTerm2: text(source?.bd?.searchTerm2),
      searchOption: text(source?.bd?.searchOption, "regex"),
      hasResults: hadResults(source?.bd),
    },
    tt: {
      searchTerm: text(source?.tt?.searchTerm),
      language: text(source?.tt?.language, "Pāḷi"),
      books: books.length ? [...books] : ["all"],
      hasResults: hadResults(source?.tt),
    },
  };
}

// Initialize the application
function initializeApp() {
  // Initialize history panel entries array
  appState.historyPanelEntries = [];

  // Load history from LOCAL storage if available
  try {
    // Load full history
    const savedFullHistory = localStorage.getItem("dpdFullHistory");
    if (savedFullHistory) {
      appState.history = JSON.parse(savedFullHistory);
      // Update history index to point to the last item
      appState.historyIndex = appState.history.length - 1;
    } else {
    }
    // Load history panel entries
    const savedHistoryPanelEntries = localStorage.getItem("dpdHistoryPanel");

    if (savedHistoryPanelEntries) {
      appState.historyPanelEntries = JSON.parse(savedHistoryPanelEntries);
    } else {
    }
  } catch (e) {
    console.log("Failed to load history from LOCAL storage:", e);
  }

  const urlParams = new URLSearchParams(window.location.search);
  const tab = urlParams.get("tab") || "dpd";
  const q = urlParams.get("q") || "";
  const q1 = urlParams.get("q1") || "";
  const q2 = urlParams.get("q2") || "";
  const option = urlParams.get("option") || "regex";
  const bookParam = urlParams.get("book") || "all";
  const lang = urlParams.get("lang") || "Pāḷi";

  const books = bookParam.split(",").map(b => b.trim()).filter(b => b);

  // The server's initial hold only applies while a DPD deep link can load.
  // URLSearchParams can also disagree with the server about duplicate keys.
  if (tab !== "dpd" || q.trim() === "") releaseInitialSearchHold();

  // Populate appState from the URL
  appState.activeTab = tab;
  appState.dpd.searchTerm = q;
  appState.bd.searchTerm1 = q1;
  appState.bd.searchTerm2 = q2;
  appState.bd.searchOption = option;
  appState.tt.searchTerm = q;
  appState.tt.books = books.length > 0 ? books : ["all"];
  appState.tt.language = lang;

  // The initial search syncs its term to the other tabs. Do it now, so this
  // entry matches the page and Back to it from a summary link keeps the results.
  const initialTerm = tab === "bd" ? q1 : q;
  if (initialTerm.trim() !== "") {
    appState.dpd.searchTerm = initialTerm;
    appState.bd.searchTerm1 = initialTerm;
    appState.tt.searchTerm = initialTerm;
  }

  // Seed the initial entry so Back can restore the empty home page.
  window.history.replaceState(navigationState(), "", window.location.href);

  // If the URL contains search parameters, perform an initial search
  if (
    (q && q.trim() !== "") ||
    (q1 && q1.trim() !== "") ||
    (q2 && q2.trim() !== "")
  ) {
    if (tab === "tt" && q && q.trim() !== "") {
      // Perform TT search - use setTimeout to ensure performTTSearch is loaded
      setTimeout(() => {
        if (typeof window.performTTSearch === "function") {
          window.performTTSearch(false);
        }
      }, 0);
    } else if (/^\d+$/.test(q.trim())) {
      performSearch(true);
    } else {
      performSearch(false);
    }
  }

  // Render the initial UI
  render();

  // Set up event listener for clear history button
  const clearHistoryButton = document.getElementById("clear-history-button");
  if (clearHistoryButton) {
    clearHistoryButton.addEventListener("click", clearHistory);
  }

  // Set up search dropdown listeners
  const searchBox = document.getElementById("search-box");
  if (searchBox) {
    searchBox.addEventListener("input", handleSearchInput);
    searchBox.addEventListener("keydown", handleSearchKeydown);
  }

  // Close dropdown when clicking outside
  document.addEventListener("click", (e) => {
    const dropdown = document.getElementById("search-dropdown");
    const searchBoxContainer = document.querySelector(".search-input-container");
    if (dropdown && !searchBoxContainer.contains(e.target)) {
      dropdown.style.display = "none";
    }
  });

  // Non-blocking Background Load Search Index
  const loadIndex = () => {
    const version = window.DPD_RELEASE_VERSION || "unknown";
    fetch(`/static/search_index.json?v=${version}`)
      .then(response => response.json())
      .then(data => {
        appState.searchIndex = data;
      })
      .catch(e => console.error("Error loading search index:", e));
  };

  if (window.requestIdleCallback) {
    window.requestIdleCallback(loadIndex);
  } else {
    setTimeout(loadIndex, 1000);
  }
}

// The latest request of each tab. An older one is stale: its response or failure
// changes nothing. Tabs count separately, so a search on one leaves the others'.
const latestRequest = { dpd: 0, bd: 0, tt: 0 };
const pendingQuery = { dpd: null, bd: null, tt: null };
const requestButtons = { dpd: "search-button", bd: "bd-search-button", tt: "tt-search-button" };

// Once released, ordinary searches do not hide the panes again.
function releaseInitialSearchHold() {
  document.documentElement.classList.remove("search-pending");
}

// A tab's request is over: the same query may run again
function endRequest(tab) {
  pendingQuery[tab] = null;
  hideLoading(requestButtons[tab]);
  // Only the current DPD request (or an explicit cancellation) owns the hold.
  if (tab === "dpd") releaseInitialSearchHold();
}

// Make pending requests stale and release what they hold on screen
function cancelRequests(tabs = ["dpd", "bd", "tt"]) {
  for (const tab of tabs) {
    latestRequest[tab]++;
    endRequest(tab);
  }
  const ttResults = document.getElementById("tt-results");
  if (tabs.includes("tt") && ttResults?.querySelector(".spinner")) {
    ttResults.innerHTML = appState.tt.resultsHTML;
  }
}

// Start a tab's request and return a check for whether it has gone stale, or
// nothing if the same query is already pending: repeat submits are not re-sent
function startRequest(tab, query) {
  if (query === pendingQuery[tab]) return null;
  latestRequest[tab]++;
  appState[tab].error = "";
  pendingQuery[tab] = query;
  const request = latestRequest[tab];
  return () => request !== latestRequest[tab];
}

// Perform a search operation
async function performSearch(addHistory = true, syncTerms = true) {
  let activeBtnId = "";
  // Only a search on the dpd or bd tab starts a request; others never reach it.
  let isStale = () => false;
  // The active tab can change while the request runs.
  const requestTab = appState.activeTab;
  if (appState.activeTab === "dpd") {
    activeBtnId = "search-button";
  } else if (appState.activeTab === "bd") {
    activeBtnId = "bd-search-button";
  }

  if (activeBtnId) {
    isStale = startRequest(requestTab, searchURL());
    if (!isStale) return;
    // A new search replaces a restored one, so its failure does not retry.
    if (addHistory) appState[requestTab].needsRefetch = false;
    showLoading(activeBtnId);
  }

  try {
    if (appState.activeTab === "dpd") {
      // DPD search
      if (appState.dpd.searchTerm.trim() !== "") {
        // Sync search term to other tabs
        if (syncTerms) {
          appState.bd.searchTerm1 = appState.dpd.searchTerm;
          appState.tt.searchTerm = appState.dpd.searchTerm;
        }

        const response = await fetch(
          `/search_json?q=${encodeURIComponent(appState.dpd.searchTerm)}&lazy=1&fold=1`
        );
        if (!response.ok) throw await responseError(response);
        const data = await response.json();
        if (isStale()) return;

        // Handle summary HTML
        const summaryResults = document.getElementById("summary-results");
        if (summaryResults) {
          if (data.summary_html && data.summary_html.trim() !== "") {
            // Get language from HTML element
            const htmlElement = document.documentElement;
            const language = htmlElement.lang || "en";

            if (language === "en") {
              summaryResults.innerHTML = '<h3 class="dpd">Summary</h3>';
            } else {
              summaryResults.innerHTML = '<h3 class="dpd">Сводка</h3>';
            }
            summaryResults.innerHTML += applyNiggahitaPreference(data.summary_html);
            summaryResults.innerHTML += "<hr class=\"dpd\">";
          } else {
            summaryResults.innerHTML = "";
          }

          // Apply summary toggle
          const summaryToggle = document.getElementById("summary-toggle");
          if (summaryToggle) {
            if (summaryToggle.checked) {
              summaryResults.style.display = "block";
            } else {
              summaryResults.style.display = "none";
            }
          }
        }

        // Create a temporary div to manipulate the HTML before storing it
        const dpdDiv = document.createElement("div");
        dpdDiv.innerHTML = data.dpd_html;
        appState.dpd.panels = data.panels || {};
        for (const panel of dpdDiv.querySelectorAll(".hidden[id]")) {
          if (Object.prototype.hasOwnProperty.call(appState.dpd.panels, panel.id)) {
            // Keep the encoded lookup key when serializing lazy panels.
            panel.dataset.panelId = encodeURIComponent(panel.id);
          }
        }

        // Apply grammar toggle settings to newly loaded content
        const grammarToggle = document.getElementById("grammar-toggle");
        if (grammarToggle && grammarToggle.checked) {
          const grammarButtons = dpdDiv.querySelectorAll(
            '[name="grammar-button"]'
          );
          const grammarDivs = dpdDiv.querySelectorAll('[name="grammar-div"]');
          grammarButtons.forEach((button) => {
            button.classList.add("active");
          });
          grammarDivs.forEach((div) => {
            fillPanel(div, false);
            div.classList.remove("hidden");
          });
        }

        // Apply example toggle settings to newly loaded content
        const exampleToggle = document.getElementById("example-toggle");
        if (exampleToggle && exampleToggle.checked) {
          const exampleButtons = dpdDiv.querySelectorAll(
            '[name="example-button"]'
          );
          const exampleDivs = dpdDiv.querySelectorAll('[name="example-div"]');
          exampleButtons.forEach((button) => {
            button.classList.add("active");
          });
          exampleDivs.forEach((div) => {
            fillPanel(div, false);
            div.classList.remove("hidden");
          });
        }

        // Store the processed HTML and original content for sandhi toggle
        const processedHTML = dpdDiv.innerHTML;
        window.dpdResultsContent = processedHTML; // Make it available globally for sandhi toggle

        // Always wrap apostrophes in spans for hiding/showing via CSS
        appState.dpd.resultsHTML = wrapApostrophesInHTML(processedHTML);
        appState.dpd.needsRefetch = false;

        // If addHistory is true, add the new state to the history stack
        if (addHistory) {
          addToHistory();
        }

        // Update the UI with the new search results
        render();

        // Initialize grammar table sorter for newly loaded content
        if (typeof window.initSorter === "function") {
          window.initSorter();
        }
      }
    } else if (appState.activeTab === "bd") {
      // BD search
      // Sync search term to other tabs (use searchTerm1 as the primary term)
      if (syncTerms && appState.bd.searchTerm1.trim() !== "") {
        appState.dpd.searchTerm = appState.bd.searchTerm1;
        appState.tt.searchTerm = appState.bd.searchTerm1;
      }

      // Always perform BD search if we're on the BD tab, regardless of whether search terms are empty
      // This ensures history is properly managed even when search terms are cleared

      const response = await fetch(
        `/bd_search?q1=${encodeURIComponent(
          appState.bd.searchTerm1
        )}&q2=${encodeURIComponent(appState.bd.searchTerm2)}&option=${appState.bd.searchOption
        }`
      );
      if (!response.ok) throw await responseError(response);
      const data = await response.text();
      if (isStale()) return;

      // Update the appState with the new search results
      appState.bd.resultsHTML = data;
      appState.bd.needsRefetch = false;

      // If addHistory is true, add the new state to the history stack
      if (addHistory) {
        addToHistory();
      }

      // Update the UI with the new search results
      render();
      // Highlight matching inflections after rendering
      highlightInflections(appState.dpd.searchTerm);
    }
  } catch (error) {
    if (isStale()) return;
    console.error("Error fetching data:", error);
    showSearchError(requestTab, error.busyMessage);
  } finally {
    if (activeBtnId && !isStale()) endRequest(requestTab);
  }
}

// The error for a failed response. Only the app's own busy answer, a 503 with
// Retry-After and nothing but its message, is shown to the visitor: any other
// body could be a proxy's. /search_json sends that message inside JSON. A body
// that cannot be read throws here, which also ends as the generic error.
async function responseError(response) {
  const error = new Error(`HTTP ${response.status}`);
  if (response.status === 503 && response.headers.get("Retry-After")) {
    const body = await response.text();
    const page = body.startsWith("{") ? JSON.parse(body).dpd_html : body;
    if (typeof page === "string") {
      error.busyMessage = page.match(/^<p class="dpd">([^<]*)<\/p>$/)?.[1];
    }
  }
  return error;
}

// Show a failed search in its tab above the results already there: a failed
// search must not take away what the user was reading. A restored tab has no
// results and stays marked, so opening it again retries. The message stays out
// of resultsHTML, which means results.
function showSearchError(tabName, message) {
  const tab = appState[tabName];

  const language = document.documentElement.lang || "en";
  if (language === "en") {
    tab.error = message || "Error fetching results.";
  } else {
    tab.error = message || "Ошибка при получении ответа.";
  }
  // On a tab the user has left, it shows when they return.
  if (tabName !== appState.activeTab) return;
  // Searches started from another tab only switch to their own when rendered.
  render(true);
}

// Render the UI based on the current state
function render(keepForm = false) {
  // Set the active tab. Any tab name other than these shows BD, as before.
  const panels = { dpd: "dpd-tab", bd: "bold-def-tab", tt: "tt-tab", dq: "dq-tab" };
  const activePanel = panels[appState.activeTab] || panels.bd;
  for (const panel of Object.values(panels)) {
    const active = panel === activePanel;
    document.getElementById(panel)?.classList.toggle("active", active);
    document.querySelector(`.tab-link[data-tab='${panel}']`)?.classList.toggle("active", active);
  }

  // Screen readers announce the selected tab, and Tab reaches only that one
  document.querySelectorAll(".tab-link[role='tab']").forEach(function (link) {
    const selected = link.classList.contains("active");
    link.setAttribute("aria-selected", selected ? "true" : "false");
    link.tabIndex = selected ? 0 : -1;
  });

  // Update the content of the search input fields
  // A failed search leaves the form as it was, as before.
  if (!keepForm) {
    const searchBox = document.getElementById("search-box");
    const bdSearchBox1 = document.getElementById("bd-search-box-1");
    const bdSearchBox2 = document.getElementById("bd-search-box-2");

    if (searchBox) searchBox.value = appState.dpd.searchTerm;
    if (bdSearchBox1) bdSearchBox1.value = appState.bd.searchTerm1;
    if (bdSearchBox2) bdSearchBox2.value = appState.bd.searchTerm2;

    const ttSearchBox = document.getElementById("tt-search-box");
    const ttLangSelect = document.getElementById("tt-lang-select");

    if (ttSearchBox) ttSearchBox.value = appState.tt.searchTerm;
    if (ttLangSelect) ttLangSelect.value = appState.tt.language;
    if (typeof window.restoreBookSelection === "function") {
      window.restoreBookSelection(appState.tt.books);
    }

    // Update the search option
    const bdSearchOptions = document.getElementsByName("option");
    if (bdSearchOptions) {
      for (const bdSearchOption of bdSearchOptions) {
        if (bdSearchOption.value === appState.bd.searchOption) {
          bdSearchOption.checked = true;
          break;
        }
      }
    }
  }

  // Update the content of the results panes
  const dpdResults = document.getElementById("dpd-results");
  const bdResults = document.getElementById("bd-results");
  const ttResults = document.getElementById("tt-results");

  // Update the history panel
  updateHistoryPanel();

  if (dpdResults) {
    // If there are no search results, show the startMessage
    if (appState.dpd.resultsHTML === "" && appState.dpd.searchTerm === "") {
      // Get the startMessage from home.js
      const startMessage = `
        <p class="message">${window.DPD_DESCRIPTION}</p>
        <p class="message">Search for Pāḷi or English words above using <b>Unicode</b> or <b>Velthuis</b> characters.</p>
        <p class="message"><b>Double click</b> on any word to search for it.</p>
        <p class="message">Adjust the <b>settings</b> to suit your preferences.</p>
        <p class="message"><b>Refresh</b> the page if you experience any problems.</p>
        <p class="message">
            <a href="https://docs.dpdict.net/webapp/" target="_blank">Click here</a>
            for more details about this website or
            <a href="https://docs.dpdict.net/" target="_blank">more information</a>
            about DPD in general.
        </p>
        <p class="message">Start by <b>double clicking</b> on any word in the list below:</p>
        <p class="message">atthi kāmarāgapariyuṭṭhitena peace kar gacchatīti Root ✓</p>
        `;
      dpdResults.innerHTML = startMessage;
    } else {
      dpdResults.innerHTML = applyNiggahitaPreference(appState.dpd.resultsHTML);
    }
    // Apply sandhi toggle to the newly rendered content
    showHideSandhi();
    // Highlight matching inflections after rendering
    highlightInflections(appState.dpd.searchTerm);
  }
  if (bdResults) {
    bdResults.innerHTML = appState.bd.resultsHTML;
  }
  if (ttResults) {
    ttResults.innerHTML = appState.tt.resultsHTML;
  }
  for (const tabName of ["dpd", "bd", "tt"]) {
    if (appState[tabName].error) {
      const error = document.createElement("div");
      error.className = "error";
      error.setAttribute("role", "alert");
      error.textContent = appState[tabName].error;
      // First, so it is seen above a long list of results.
      document.getElementById(`${tabName}-results`).prepend(error);
    }
  }

  // Focus the search box for the active tab
  if (!keepForm) focusActiveTabSearchBox();
}

// Switch to a different tab
function switchTab(tabName) {
  // Navigation ends the initial DPD-only layout hold even if its fetch is slow.
  if (tabName !== "dpd") releaseInitialSearchHold();
  // Update appState.activeTab
  appState.activeTab = tabName;

  // Add the new state to the history stack
  // addToHistory();

  // Refetch results that Back/Forward restored only as a query. The marker
  // stays until a search succeeds, so a failed one retries on the next visit.
  // Terms are not synced: the other tabs keep what the History entry restored.
  const tab = appState[tabName];
  const refetch = tab.needsRefetch && tab.resultsHTML === "" && pendingQuery[tabName] === null;
  if (refetch) tab.error = "";

  // Display the new active tab
  render();

  if (refetch) {
    if (tabName === "tt") {
      if (typeof window.performTTSearch === "function") window.performTTSearch(false, false);
    } else {
      performSearch(false, false);
    }
  }
}

// Extract ID and title from HTML results for numeric ID searches
function extractIdAndTitleFromHTML(html) {
  // Create a temporary div to parse the HTML
  const tempDiv = document.createElement("div");
  tempDiv.innerHTML = html;

  // Find the first h3 element with an id attribute
  const h3Element = tempDiv.querySelector("h3[id]");
  if (h3Element) {
    const id = h3Element.getAttribute("id");
    const title = h3Element.textContent;
    return { id, title };
  }

  return null;
}

// Add a new state to the history array
function addToHistory() {
  // Create a snapshot of the current state (excluding large HTML content)
  const stateSnapshot = {
    activeTab: appState.activeTab,
    dpd: {
      searchTerm: appState.dpd.searchTerm,
      // Exclude resultsHTML to prevent localStorage quota issues
    },
    bd: {
      searchTerm1: appState.bd.searchTerm1,
      searchTerm2: appState.bd.searchTerm2,
      searchOption: appState.bd.searchOption,
      // Exclude resultsHTML to prevent localStorage quota issues
    },
    tt: {
      searchTerm: appState.tt.searchTerm,
      language: appState.tt.language,
      books: appState.tt.books,
    }
  };

  // Handle the history stack (truncating forward history if necessary)
  if (appState.historyIndex < appState.history.length - 1) {
    // Truncate forward history
    appState.history = appState.history.slice(0, appState.historyIndex + 1);
  }

  // Add the new state to the history array
  appState.history.push(stateSnapshot);
  appState.historyIndex = appState.history.length - 1;

  // For the history panel, we only care about DPD search terms
  if (appState.activeTab === "dpd" && appState.dpd.searchTerm) {
    // Check if the search term is numeric (ID search)
    if (/^\d+$/.test(appState.dpd.searchTerm) && appState.dpd.resultsHTML) {
      // Extract ID and title from results
      const idTitleInfo = extractIdAndTitleFromHTML(appState.dpd.resultsHTML);
      if (idTitleInfo) {
        // Create a simple string entry with ID and title
        const historyEntry = `${appState.dpd.searchTerm} ${idTitleInfo.title}`;

        // Check if this entry already exists in history
        const existingIndex =
          appState.historyPanelEntries.indexOf(historyEntry);
        if (existingIndex > -1) {
          // Move existing entry to the beginning of the history
          const existingEntry = appState.historyPanelEntries.splice(
            existingIndex,
            1
          )[0];
          appState.historyPanelEntries.unshift(existingEntry);
        } else {
          // Add new entry to the beginning of the history
          appState.historyPanelEntries.unshift(historyEntry);

          // Limit to 250 entries
          if (appState.historyPanelEntries.length > 250) {
            appState.historyPanelEntries = appState.historyPanelEntries.slice(
              0,
              250
            );
          }
        }
      } else {
        // Fallback to regular search term if extraction failed
        const existingIndex = appState.historyPanelEntries.indexOf(
          appState.dpd.searchTerm
        );
        if (existingIndex > -1) {
          // Move existing entry to the beginning of the history
          const existingEntry = appState.historyPanelEntries.splice(
            existingIndex,
            1
          )[0];
          appState.historyPanelEntries.unshift(existingEntry);
        } else {
          // Add new entry to the beginning of the history
          appState.historyPanelEntries.unshift(appState.dpd.searchTerm);

          // Limit to 250 entries
          if (appState.historyPanelEntries.length > 250) {
            appState.historyPanelEntries = appState.historyPanelEntries.slice(
              0,
              250
            );
          }
        }
      }
    } else {
      // Regular search term - existing logic with moving to top
      const existingIndex = appState.historyPanelEntries.indexOf(
        appState.dpd.searchTerm
      );
      if (existingIndex > -1) {
        // Move existing entry to the beginning of the history
        const existingEntry = appState.historyPanelEntries.splice(
          existingIndex,
          1
        )[0];
        appState.historyPanelEntries.unshift(existingEntry);
      } else {
        // Add new entry to the beginning of the history
        appState.historyPanelEntries.unshift(appState.dpd.searchTerm);

        // Limit to 250 entries
        if (appState.historyPanelEntries.length > 250) {
          appState.historyPanelEntries = appState.historyPanelEntries.slice(
            0,
            250
          );
        }
      }
    }

    // Save history panel entries to LOCAL storage (persists across tabs)
    try {
      const historyPanelString = JSON.stringify(appState.historyPanelEntries);
      localStorage.setItem("dpdHistoryPanel", historyPanelString);
    } catch (e) {
      console.log("Failed to save history panel entries to LOCAL storage:", e);
    }
  }

  // Save full history to LOCAL storage (persists across tabs)
  try {
    const historyString = JSON.stringify(appState.history);
    localStorage.setItem("dpdFullHistory", historyString);

    // Verify that the history was actually saved
    const verification = localStorage.getItem("dpdFullHistory");
  } catch (e) {
    console.log("Failed to save full history to LOCAL storage:", e);
  }

  // Update the browser's URL
  updateURL();

  // Log the history update for debugging
}

// Whether the active tab has a search to put in the URL
function hasActiveQuery() {
  if (appState.activeTab === "bd") {
    return Boolean(appState.bd.searchTerm1 || appState.bd.searchTerm2);
  }
  return Boolean(appState[appState.activeTab].searchTerm);
}

// Update the browser's URL
function updateURL() {
  // Update the browser's URL using history.pushState()
  window.history.pushState(navigationState(), "", searchURL());
}

// The URL for the active tab's search
function searchURL() {
  let url;
  if (appState.activeTab === "dpd") {
    url = `/?tab=dpd&q=${encodeURIComponent(appState.dpd.searchTerm)}`;
  } else if (appState.activeTab === "bd") {
    url = `/?tab=bd&q1=${encodeURIComponent(
      appState.bd.searchTerm1
    )}&q2=${encodeURIComponent(appState.bd.searchTerm2)}&option=${appState.bd.searchOption
      }`;
  } else if (appState.activeTab === "tt") {
    url = `/?tab=tt&q=${encodeURIComponent(appState.tt.searchTerm)}&book=${encodeURIComponent(appState.tt.books.join(","))}&lang=${encodeURIComponent(appState.tt.language)}`;
  }
  return url;
}

// Handle browser back/forward navigation
function handlePopState(event) {
  // In-page links, such as summary entries, add History entries without
  // state; the search on screen stays as it is.
  if (!event.state) return;
  const state = navigationState(event.state);
  const sameQuery = tab => Object.keys(state[tab]).every(key => key === "hasResults" ||
    JSON.stringify(state[tab][key]) === JSON.stringify(appState[tab][key]));
  // Returning to the search already on screen, e.g. Back from a summary
  // link, keeps the page as it is instead of refetching it.
  if (state.activeTab === appState.activeTab && appState[state.activeTab].resultsHTML !== "" &&
    ["dpd", "bd", "tt"].every(sameQuery)) {
    window.history.replaceState(
      state, "", hasActiveQuery() ? searchURL() : window.location.href);
    return;
  }
  // Every tab now restores the entry, so replies to earlier searches are stale.
  cancelRequests();
  appState.activeTab = state.activeTab;
  let keptDpdResults = false;
  for (const tab of ["dpd", "bd", "tt"]) {
    const { hasResults, ...query } = state[tab];
    const current = appState[tab];
    // An inactive tab keeps results already in memory for the same query;
    // otherwise, if it had results, they are refetched when it is opened.
    const keep = tab !== state.activeTab && hasResults && current.resultsHTML !== "" &&
      sameQuery(tab);
    appState[tab] = {
      ...query,
      resultsHTML: keep ? current.resultsHTML : "",
      needsRefetch: tab !== state.activeTab && hasResults && !keep,
    };
    if (tab === "dpd") {
      // The retained HTML contains empty shells, so keep its contents too.
      appState.dpd.panels = keep ? current.panels || {} : {};
      keptDpdResults = keep;
    }
  }
  const summary = document.getElementById("summary-results");
  if (summary && !keptDpdResults) summary.innerHTML = "";

  // Upgrade legacy entries without retaining their large payloads, keeping
  // each tab's result marker, and restore the entry's search URL so
  // reloading or copying it keeps the search.
  window.history.replaceState(
    state, "", hasActiveQuery() ? searchURL() : window.location.href);

  // TT reads its DOM controls: restore them before starting the refetch.
  // This also clears stale panels and restores focus for an empty entry.
  render();
  // The active tab's search is a restored one: it leaves the other tabs'
  // terms alone, and is marked so a failure retries when the tab is reopened,
  // even for an entry seeded before its first search finished.
  const active = appState.activeTab;
  const restoring =
    (active === "dpd" && appState.dpd.searchTerm) ||
    // An empty BD search still shows a "0 results" message worth restoring.
    (active === "bd" && (appState.bd.searchTerm1 || appState.bd.searchTerm2 || state.bd.hasResults)) ||
    (active === "tt" && appState.tt.searchTerm && typeof window.performTTSearch === "function");
  if (!restoring) return;
  appState[active].needsRefetch = true;
  if (active === "tt") {
    window.performTTSearch(false, false);
  } else {
    performSearch(false, false);
  }
}

// Set up event listeners when the page loads
document.addEventListener("DOMContentLoaded", function () {
  // Initialize the application
  initializeApp();

  // Set up event listener for browser back/forward buttons
  window.addEventListener("popstate", handlePopState);

  // Set up event listeners for tab switching
  const dpdTabLink = document.querySelector(".tab-link:nth-child(1)");
  const bdTabLink = document.querySelector(".tab-link:nth-child(2)");

  if (dpdTabLink) {
    dpdTabLink.addEventListener("click", function (e) {
      e.preventDefault();
      switchTab("dpd");
    });
  }

  if (bdTabLink) {
    bdTabLink.addEventListener("click", function (e) {
      e.preventDefault();
      switchTab("bd");
    });
  }

  const ttTabLink = document.querySelector(".tab-link[data-tab='tt-tab']");
  if (ttTabLink) {
    ttTabLink.addEventListener("click", function (e) {
      e.preventDefault();
      switchTab("tt");
    });
  }

  const dqTabLink = document.querySelector(".tab-link[data-tab='dq-tab']");
  if (dqTabLink) {
    dqTabLink.addEventListener("click", function (e) {
      e.preventDefault();
      switchTab("dq");
    });
  }

  // Arrow keys, Home and End move between the tabs; Enter or Space opens one
  const tabList = document.querySelector(".tab-buttons[role='tablist']");
  if (tabList) {
    tabList.addEventListener("keydown", function (e) {
      const tabs = Array.from(tabList.querySelectorAll("[role='tab']"));
      const current = tabs.indexOf(document.activeElement);
      if (current < 0) return;
      const next = {
        ArrowRight: (current + 1) % tabs.length,
        ArrowLeft: (current - 1 + tabs.length) % tabs.length,
        Home: 0,
        End: tabs.length - 1,
      }[e.key];
      if (next === undefined) return;
      e.preventDefault();
      tabs[next].focus();
    });
  }

  // Set up event listeners for search forms
  const searchForm = document.getElementById("search-form");
  const bdSearchButton = document.getElementById("bd-search-button");
  const bdSearchBox1 = document.getElementById("bd-search-box-1");
  const bdSearchBox2 = document.getElementById("bd-search-box-2");

  if (searchForm) {
    searchForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const searchBox = document.getElementById("search-box");
      if (searchBox) {
        appState.dpd.searchTerm = searchBox.value;
        performSearch();
      }
    });
  }

  if (bdSearchButton) {
    bdSearchButton.addEventListener("click", function (e) {
      e.preventDefault();

      if (bdSearchBox1) appState.bd.searchTerm1 = bdSearchBox1.value;
      if (bdSearchBox2) appState.bd.searchTerm2 = bdSearchBox2.value;

      // Get selected option
      const bdSearchOptions = document.getElementsByName("option");
      for (const option of bdSearchOptions) {
        if (option.checked) {
          appState.bd.searchOption = option.value;
          break;
        }
      }

      performSearch();
    });
  }

  // Add event listeners for BD search boxes to trigger search on Enter key
  if (bdSearchBox1) {
    bdSearchBox1.addEventListener("keydown", function (e) {
      if (e.key === "Enter") {
        e.preventDefault();
        appState.bd.searchTerm1 = bdSearchBox1.value;
        // Get selected option
        const bdSearchOptions = document.getElementsByName("option");
        for (const option of bdSearchOptions) {
          if (option.checked) {
            appState.bd.searchOption = option.value;
            break;
          }
        }
        performSearch();
      }
    });
  }

  if (bdSearchBox2) {
    bdSearchBox2.addEventListener("keydown", function (e) {
      if (e.key === "Enter") {
        e.preventDefault();
        // Update both search terms to ensure they have the current values from the input fields
        if (bdSearchBox1) appState.bd.searchTerm1 = bdSearchBox1.value;
        if (bdSearchBox2) appState.bd.searchTerm2 = bdSearchBox2.value;
        // Get selected option
        const bdSearchOptions = document.getElementsByName("option");
        for (const option of bdSearchOptions) {
          if (option.checked) {
            appState.bd.searchOption = option.value;
            break;
          }
        }
        performSearch();
      }
    });
  }

  // Add touch double-tap functionality
  const doubleTapDelay = 300; // milliseconds between taps to count as double-tap
  let lastTap = 0; // Last tap timestamp

  // Add touch listeners for DPD pane
  const dpdPane = document.getElementById("dpd-pane");
  const historyPane = document.getElementById("history-pane");
  if (dpdPane) {
    dpdPane.addEventListener("touchend", function (event) {
      const currentTime = new Date().getTime();
      const tapLength = currentTime - lastTap;

      // Detect double-tap
      if (tapLength < doubleTapDelay && tapLength > 0) {
        // Prevent default behavior (like zooming)
        event.preventDefault();

        // Helper function to get word under point
        const getWordAtPoint = (x, y) => {
          let range;
          if (document.caretRangeFromPoint) {
            range = document.caretRangeFromPoint(x, y);
          } else if (document.caretPositionFromPoint) {
            const pos = document.caretPositionFromPoint(x, y);
            range = document.createRange();
            range.setStart(pos.offsetNode, pos.offset);
            range.collapse(true);
          }

          if (range && range.startContainer.nodeType === Node.TEXT_NODE) {
            // Expand range to word boundaries
            const textNode = range.startContainer;
            const text = textNode.textContent;
            let start = range.startOffset;
            let end = range.startOffset;

            // Move start back to beginning of word
            while (start > 0 && /[\w\u0080-\uFFFF]/.test(text.charAt(start - 1))) {
              start--;
            }
            // Move end forward to end of word
            while (end < text.length && /[\w\u0080-\uFFFF]/.test(text.charAt(end))) {
              end++;
            }

            if (start < end) {
              const wordRange = document.createRange();
              wordRange.setStart(textNode, start);
              wordRange.setEnd(textNode, end);
              return { word: text.substring(start, end), range: wordRange };
            }
          }
          return null;
        };

        // Try to get existing selection first
        let selection = window.getSelection().toString();
        let wordToSearch = "";

        if (selection.trim() !== "") {
          wordToSearch = selection;
        } else {
          // If no selection, try to identify word at tap point
          const touch = event.changedTouches[0];
          const result = getWordAtPoint(touch.clientX, touch.clientY);
          if (result) {
            wordToSearch = result.word;
            // Visually select the word
            const sel = window.getSelection();
            sel.removeAllRanges();
            sel.addRange(result.range);
          }
        }

        if (wordToSearch.trim() !== "") {
          // Update appState before calling performSearch to prevent flashing
          if (typeof appState !== "undefined" && appState.activeTab === "dpd") {
            appState.dpd.searchTerm = wordToSearch;
          }
          const searchBox = document.getElementById("search-box");
          if (searchBox) {
            searchBox.value = wordToSearch;
            performSearch();
          }
        }
      }

      lastTap = currentTime;
    });
  }

  if (historyPane) {
    historyPane.addEventListener("touchend", function (event) {
      const currentTime = new Date().getTime();
      const tapLength = currentTime - lastTap;

      // Detect double-tap
      if (tapLength < doubleTapDelay && tapLength > 0) {
        // Prevent default behavior (like zooming)
        event.preventDefault();

        // Helper function to get word under point
        const getWordAtPoint = (x, y) => {
          let range;
          if (document.caretRangeFromPoint) {
            range = document.caretRangeFromPoint(x, y);
          } else if (document.caretPositionFromPoint) {
            const pos = document.caretPositionFromPoint(x, y);
            range = document.createRange();
            range.setStart(pos.offsetNode, pos.offset);
            range.collapse(true);
          }

          if (range && range.startContainer.nodeType === Node.TEXT_NODE) {
            // Expand range to word boundaries
            const textNode = range.startContainer;
            const text = textNode.textContent;
            let start = range.startOffset;
            let end = range.startOffset;

            // Move start back to beginning of word
            while (start > 0 && /[\w\u0080-\uFFFF]/.test(text.charAt(start - 1))) {
              start--;
            }
            // Move end forward to end of word
            while (end < text.length && /[\w\u0080-\uFFFF]/.test(text.charAt(end))) {
              end++;
            }

            if (start < end) {
              const wordRange = document.createRange();
              wordRange.setStart(textNode, start);
              wordRange.setEnd(textNode, end);
              return { word: text.substring(start, end), range: wordRange };
            }
          }
          return null;
        };

        // Try to get existing selection first
        let selection = window.getSelection().toString();
        let wordToSearch = "";

        if (selection.trim() !== "") {
          wordToSearch = selection;
        } else {
          // If no selection, try to identify word at tap point
          const touch = event.changedTouches[0];
          const result = getWordAtPoint(touch.clientX, touch.clientY);
          if (result) {
            wordToSearch = result.word;
            // Visually select the word
            const sel = window.getSelection();
            sel.removeAllRanges();
            sel.addRange(result.range);
          }
        }

        if (wordToSearch.trim() !== "") {
          // Update appState before calling performSearch to prevent flashing
          if (typeof appState !== "undefined" && appState.activeTab === "dpd") {
            appState.dpd.searchTerm = wordToSearch;
          }
          const searchBox = document.getElementById("search-box");
          if (searchBox) {
            searchBox.value = wordToSearch;
            performSearch();
          }
        }
      }

      lastTap = currentTime;
    });
  }

  // Add touch listener for BD results area
  const bdResults = document.getElementById("bd-results");
  if (bdResults) {
    bdResults.addEventListener("touchend", function (event) {
      const currentTime = new Date().getTime();
      const tapLength = currentTime - lastTap;

      // Detect double-tap
      if (tapLength < doubleTapDelay && tapLength > 0) {
        // Prevent default behavior (like zooming)
        event.preventDefault();

        // Helper function to get word under point (replicated to ensure scope availability)
        const getWordAtPoint = (x, y) => {
          let range;
          if (document.caretRangeFromPoint) {
            range = document.caretRangeFromPoint(x, y);
          } else if (document.caretPositionFromPoint) {
            const pos = document.caretPositionFromPoint(x, y);
            range = document.createRange();
            range.setStart(pos.offsetNode, pos.offset);
            range.collapse(true);
          }

          if (range && range.startContainer.nodeType === Node.TEXT_NODE) {
            // Expand range to word boundaries
            const textNode = range.startContainer;
            const text = textNode.textContent;
            let start = range.startOffset;
            let end = range.startOffset;

            // Move start back to beginning of word
            while (start > 0 && /[\w\u0080-\uFFFF]/.test(text.charAt(start - 1))) {
              start--;
            }
            // Move end forward to end of word
            while (end < text.length && /[\w\u0080-\uFFFF]/.test(text.charAt(end))) {
              end++;
            }

            if (start < end) {
              const wordRange = document.createRange();
              wordRange.setStart(textNode, start);
              wordRange.setEnd(textNode, end);
              return { word: text.substring(start, end), range: wordRange };
            }
          }
          return null;
        };

        // Try to get existing selection first
        let selection = window.getSelection().toString();
        let wordToSearch = "";

        if (selection.trim() !== "") {
          wordToSearch = selection;
        } else {
          // If no selection, try to identify word at tap point
          const touch = event.changedTouches[0];
          const result = getWordAtPoint(touch.clientX, touch.clientY);
          if (result) {
            wordToSearch = result.word;
            // Visually select the word
            const sel = window.getSelection();
            sel.removeAllRanges();
            sel.addRange(result.range);
          }
        }

        if (wordToSearch.trim() !== "") {
          // Switch to BD tab if not already active
          if (typeof appState !== "undefined" && appState.activeTab !== "bd") {
            switchTab("bd");
          }

          // Set the selected text in the first BD search box
          const bdSearchBox1 = document.getElementById("bd-search-box-1");
          if (bdSearchBox1) {
            bdSearchBox1.value = wordToSearch;
            // Update appState
            if (typeof appState !== "undefined") {
              appState.bd.searchTerm1 = wordToSearch;
            }
            // Trigger BD search
            performSearch();
          }
        }
      }

      lastTap = currentTime;
    });
  }
});

// Helper function to wrap apostrophes in span elements for hiding
function wrapApostrophesInHTML(html) {
  // Create a temporary div to manipulate the HTML
  const tempDiv = document.createElement("div");
  tempDiv.innerHTML = html;
  for (const button of tempDiv.querySelectorAll("[data-headword]")) {
    // Display spelling can change, but audio must request the server's key.
    if (!button.dataset.audioHeadword) {
      button.dataset.audioHeadword = encodeURIComponent(button.dataset.headword);
    }
  }

  // Get all text nodes in the element
  const walker = document.createTreeWalker(
    tempDiv,
    NodeFilter.SHOW_TEXT,
    null,
    false
  );

  const textNodes = [];
  let node;

  // Collect all text nodes first
  while ((node = walker.nextNode())) {
    // Only process text nodes that contain apostrophes
    if (node.nodeValue.includes("'")) {
      textNodes.push(node);
    }
  }

  // Process each text node
  textNodes.forEach((textNode) => {
    const text = textNode.nodeValue;
    // Skip if text doesn't contain apostrophes
    if (!text.includes("'")) return;

    // Create a fragment to hold the new nodes
    const fragment = document.createDocumentFragment();
    let lastIndex = 0;
    let match;

    // Find all apostrophes using regex
    const regex = /'/g;
    let matchIndex;

    // Process each apostrophe
    while ((match = regex.exec(text)) !== null) {
      matchIndex = match.index;

      // Add text before the apostrophe
      if (matchIndex > lastIndex) {
        fragment.appendChild(
          document.createTextNode(text.substring(lastIndex, matchIndex))
        );
      }

      // Add the apostrophe wrapped in a span
      const span = document.createElement("span");
      span.className = "apostrophe";
      span.textContent = "'";
      fragment.appendChild(span);

      lastIndex = matchIndex + 1;
    }

    // Add any remaining text after the last apostrophe
    if (lastIndex < text.length) {
      fragment.appendChild(document.createTextNode(text.substring(lastIndex)));
    }

    // Replace the text node with our new fragment
    textNode.parentNode.replaceChild(fragment, textNode);
  });

  // Return the modified HTML
  return tempDiv.innerHTML;
}

// Function to update the history panel
function updateHistoryPanel() {
  const historyListPane = document.getElementById("history-list-pane");
  if (!historyListPane) {
    console.log("History list pane not found");
    return;
  }

  // Clear the current content
  historyListPane.innerHTML = "";

  // Create a list element
  const ul = document.createElement("ul");

  // Process each history entry
  appState.historyPanelEntries.forEach((entry, index) => {
    const li = document.createElement("li");
    li.style.cursor = "text"; // Show text cursor instead of pointer

    // Handle string entries (both plain strings and ID-title combinations)
    if (typeof entry === "string") {
      li.textContent = entry || "(empty)";
    }

    ul.appendChild(li);
  });

  // Stored history terms stay unchanged; normalize only the displayed list.
  if (document.getElementById("niggahita-toggle")?.checked) {
    niggahitaUp(ul);
  } else {
    niggahitaDown(ul);
  }

  // Add the list to the history panel
  historyListPane.appendChild(ul);
}

// Function to clear the history
function clearHistory() {
  // Clear the history array
  appState.history = [];
  appState.historyIndex = -1;

  // Clear the history panel entries
  appState.historyPanelEntries = [];

  // Remove history from LOCAL storage
  try {
    localStorage.removeItem("dpdFullHistory");
    localStorage.removeItem("dpdHistoryPanel");
  } catch (e) {
    console.log("Failed to remove history from LOCAL storage:", e);
  }

  // Update the history panel
  updateHistoryPanel();

  // Update the URL to remove query parameters
  window.history.pushState(navigationState(), "", "/");
}

// Function to perform a search for a specific history item
function searchHistoryItem(entry) {
  // Determine the search term based on entry type
  let searchTerm;
  if (typeof entry === "string") {
    searchTerm = entry;
  } else if (typeof entry === "object" && entry.id) {
    searchTerm = entry.id;
  } else {
    return; // Invalid entry
  }

  // Move the searched item to the top of the list
  let entryIndex = -1;
  for (let i = 0; i < appState.historyPanelEntries.length; i++) {
    const historyEntry = appState.historyPanelEntries[i];
    if (
      typeof entry === "string" &&
      typeof historyEntry === "string" &&
      entry === historyEntry
    ) {
      entryIndex = i;
      break;
    } else if (
      typeof entry === "object" &&
      typeof historyEntry === "object" &&
      entry.id === historyEntry.id
    ) {
      entryIndex = i;
      break;
    }
  }

  if (entryIndex > -1) {
    // Remove the entry from its current position
    appState.historyPanelEntries.splice(entryIndex, 1);
    // Add it to the beginning of the list
    appState.historyPanelEntries.unshift(entry);
    // Update the history panel
    updateHistoryPanel();
    // Save to localStorage
    try {
      const historyPanelString = JSON.stringify(appState.historyPanelEntries);
      localStorage.setItem("dpdHistoryPanel", historyPanelString);
    } catch (e) {
      console.log("Failed to save history panel entries to LOCAL storage:", e);
    }
  }

  // Set the search term in the search box
  const searchBox = document.getElementById("search-box");
  if (searchBox) {
    searchBox.value = searchTerm;
  }

  // Update appState with the search term
  appState.dpd.searchTerm = searchTerm;

  // Perform the search
  performSearch();
}

// Function to restore a specific history state (deprecated)
function restoreHistoryState(index) {
  if (index >= 0 && index < appState.history.length) {
    // Get the state from history
    const state = appState.history[index];

    // For DPD searches, perform a simple search
    if (state.activeTab === "dpd" && state.dpd.searchTerm) {
      searchHistoryItem(state.dpd.searchTerm);
    }
  }
}

// Apply the current text form to both restored results and newly built panels.
function applyNiggahitaPreference(html) {
  const content = document.createElement("div");
  content.innerHTML = html;
  if (document.getElementById("niggahita-toggle")?.checked) {
    niggahitaUp(content);
  } else {
    niggahitaDown(content);
  }
  return content.innerHTML;
}

// Hidden panels arrive empty, with their contents in appState.dpd.panels (see
// lazy_panels.py), so a search builds only what is shown. A panel is built the
// first time it's opened. wrap is false when the caller wraps apostrophes in
// the whole results afterwards.
function fillPanel(panel, wrap = true) {
  const key = panel.dataset.panelId
    ? decodeURIComponent(panel.dataset.panelId) : panel.id;
  const html = appState.dpd.panels[key];
  if (html === undefined || panel.childNodes.length) return false;
  // On initial loading, the caller wraps the whole result before rendering.
  // Preserve the original audio keys before applying the display preference.
  panel.innerHTML = wrap
    ? applyNiggahitaPreference(wrapApostrophesInHTML(html)) : html;
  return true;
}

function openPanels(panels) {
  let filled = false;
  for (const panel of panels) {
    if (panel && fillPanel(panel)) filled = true;
  }
  if (!filled) return;
  highlightInflections(appState.dpd.searchTerm);
  if (typeof window.initSorter === "function") {
    window.initSorter();
  }
}
window.openPanels = openPanels;

// Function to highlight matching inflections in tables
function highlightInflections(searchTerm) {
  if (!searchTerm) return;

  // Normalize the incoming searchTerm to text
  const tempDiv = document.createElement("div");
  tempDiv.textContent = searchTerm;
  if (document.getElementById("niggahita-toggle")?.checked) {
    niggahitaUp(tempDiv);
  } else {
    niggahitaDown(tempDiv);
  }
  const normalizedSearch = tempDiv.textContent;

  // Find all inflection tables
  const inflectionTables = document.querySelectorAll("table.inflection");

  // Process each inflection table
  inflectionTables.forEach(function (table) {
    // Find all td elements (inflection cells)
    const cells = table.querySelectorAll("td");

    // Process each cell
    cells.forEach(function (cell) {
      // Get the innerHTML of the cell
      const cellHTML = cell.innerHTML;

      // Split the cell content by <br> tags to get individual inflections
      const parts = cellHTML.split(/<br\s*\/?>/i);

      let modified = false;
      const newParts = parts.map(function (part) {
        // Create a temporary element to get the text content of this part
        const tempElement = document.createElement("div");
        tempElement.innerHTML = part;
        const partText = tempElement.textContent || "";

        // Check if the normalized search term matches this part exactly
        if (partText === normalizedSearch) {
          // Create a span and set its textContent to partText
          const span = document.createElement("span");
          span.className = "inflection-highlight";
          span.textContent = partText;
          modified = true;
          return span.outerHTML;
        }
        return part;
      });

      // If we modified any parts, update the cell content
      if (modified) {
        cell.innerHTML = newParts.join("<br>");
      }
    });
  });
}

// Helper function to show loading state on a button
function showLoading(buttonId) {
  const button = document.getElementById(buttonId);
  if (button) {
    button.dataset.originalText = button.textContent;
    button.classList.add("loading");
    button.disabled = true;
  }
}

// Strip diacritics from a string
function stripDiacritics(text) {
  if (!text) return "";
  // Remove root sign and spaces for matching
  const clean = text.replace(/[√ ]/g, "");
  return clean.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}

// Binary Search for prefix matching
function findFirstMatch(arr, query) {
  let low = 0;
  let high = arr.length - 1;
  let result = -1;

  while (low <= high) {
    const mid = Math.floor((low + high) / 2);
    const midKey = arr[mid].split("|")[0];

    if (midKey >= query) {
      result = mid;
      high = mid - 1;
    } else {
      low = mid + 1;
    }
  }
  return result;
}

// Search Dropdown Logic
let dropdownIndex = -1;
let debounceTimer;

function updateDropdown(query) {
  const dropdown = document.getElementById("search-dropdown");
  if (!dropdown) return;

  if (query.length < 2 || appState.searchIndex.length === 0) {
    dropdown.style.display = "none";
    return;
  }

  const normalizedQuery = stripDiacritics(query).toLowerCase();
  const matches = [];

  // Find matches using binary search
  let index = findFirstMatch(appState.searchIndex, normalizedQuery);
  
  if (index !== -1) {
    while (index < appState.searchIndex.length) {
      const entry = appState.searchIndex[index];
      const parts = entry.split("|");
      const key = parts[0];
      
      if (!key.startsWith(normalizedQuery)) break;
      
      // Add all Unicode values associated with this ASCII key
      for (let i = 1; i < parts.length; i++) {
        matches.push(parts[i]);
      }
      
      if (matches.length >= 100) break;
      index++;
    }
  }

  // Sort matches: shortest ASCII first, then alphabetically
  matches.sort((a, b) => {
    const cleanA = stripDiacritics(a).toLowerCase();
    const cleanB = stripDiacritics(b).toLowerCase();
    if (cleanA.length !== cleanB.length) return cleanA.length - cleanB.length;
    if (cleanA !== cleanB) return cleanA.localeCompare(cleanB);
    return a.localeCompare(b);
  });

  const finalMatches = matches.slice(0, 100);

  if (finalMatches.length > 0) {
    dropdown.innerHTML = "";
    finalMatches.forEach((term, index) => {
      const item = document.createElement("div");
      item.className = "dropdown-item";
      item.textContent = term;
      item.addEventListener("click", () => {
        const searchBox = document.getElementById("search-box");
        searchBox.value = term;
        appState.dpd.searchTerm = term;
        dropdown.style.display = "none";
        performSearch();
      });
      dropdown.appendChild(item);
    });
    dropdown.style.display = "block";
    dropdownIndex = -1;
  } else {
    dropdown.style.display = "none";
  }
}

function handleSearchInput(e) {
  clearTimeout(debounceTimer);
  const query = e.target.value;
  debounceTimer = setTimeout(() => {
    updateDropdown(query);
  }, 200);
}

function handleSearchKeydown(e) {
  const dropdown = document.getElementById("search-dropdown");
  if (!dropdown || dropdown.style.display === "none") return;

  const items = dropdown.querySelectorAll(".dropdown-item");

  if (e.key === "ArrowDown") {
    e.preventDefault();
    dropdownIndex = (dropdownIndex + 1) % items.length;
    updateDropdownSelection(items);
  } else if (e.key === "ArrowUp") {
    e.preventDefault();
    dropdownIndex = (dropdownIndex - 1 + items.length) % items.length;
    updateDropdownSelection(items);
  } else if (e.key === "Enter" && dropdownIndex > -1) {
    e.preventDefault();
    items[dropdownIndex].click();
  } else if (e.key === "Escape") {
    dropdown.style.display = "none";
  }
}

function updateDropdownSelection(items) {
  items.forEach((item, index) => {
    if (index === dropdownIndex) {
      item.classList.add("selected");
      item.scrollIntoView({ block: "nearest" });
    } else {
      item.classList.remove("selected");
    }
  });
}

// Helper function to hide loading state on a button
function hideLoading(buttonId) {
  const button = document.getElementById(buttonId);
  if (button) {
    button.classList.remove("loading");
    button.disabled = false;
    if (button.dataset.originalText) {
      button.textContent = button.dataset.originalText;
    }
  }
}

function focusActiveTabSearchBox() {
  if (appState.activeTab === "dpd") {
    const searchBox = document.getElementById("search-box");
    if (searchBox) searchBox.focus();
  } else if (appState.activeTab === "bd") {
    const bdSearchBox = document.getElementById("bd-search-box-1");
    if (bdSearchBox) bdSearchBox.focus();
  } else if (appState.activeTab === "tt") {
    const ttSearchBox = document.getElementById("tt-search-box");
    if (ttSearchBox) ttSearchBox.focus();
  } else if (appState.activeTab === "dq") {
    // A search finishing on another tab renders again: leave the cursor in
    // whichever query field the user is typing in
    const dqTab = document.getElementById("dq-tab");
    const dqValueBox = document.querySelector("#dq-filters .dq-value");
    if (dqValueBox && !dqTab?.contains(document.activeElement)) dqValueBox.focus();
  }
}

// Expose performSearch to the global scope
window.performSearch = performSearch;
window.switchTab = switchTab;
window.updateHistoryPanel = updateHistoryPanel;
window.clearHistory = clearHistory;
window.searchHistoryItem = searchHistoryItem;
window.showLoading = showLoading;
window.hideLoading = hideLoading;
window.focusActiveTabSearchBox = focusActiveTabSearchBox;
