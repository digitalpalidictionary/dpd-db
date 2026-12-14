function playAudio(headword, gender) {
    if (!headword) return;
    
    const validGenders = ["male", "female", "male1", "male2", "female1"];
    if (!validGenders.includes(gender)) {
        gender = "male";
        try {
            const audioToggle = localStorage.getItem("audio-toggle");
            if (audioToggle === "true") {
                gender = "female";
            }
        } catch (e) {}
    }

    const url = '/audio/' + encodeURIComponent(headword) + '?gender=' + gender;
    var audio = new Audio(url);
    audio.play().catch(function (error) {
        console.error("Audio playback error:", error);
    });
}

// Attach to window so it's always accessible
window.playAudio = playAudio;

// Global delegated click listener
document.addEventListener("click", function (event) {
    // A long variants list starts folded (variant.html); its button shows or hides the rest
    var moreButton = event.target.closest(".variants-more");
    if (moreButton) {
        var table = moreButton.closest(".dpd").querySelector("table.variants");
        var expand = moreButton.getAttribute("aria-expanded") !== "true";
        table.querySelectorAll(".variant-more").forEach(function (row) {
            row.classList.toggle("hidden", !expand);
        });
        moreButton.setAttribute("aria-expanded", expand ? "true" : "false");
        moreButton.textContent = expand
            ? moreButton.getAttribute("data-less")
            : moreButton.getAttribute("data-more");
        if (!expand) {
            moreButton.scrollIntoView({ block: "nearest" });
        }
        return;
    }

    var playButton = event.target.closest(".dpd-button.play");
    if (playButton) {
        const audioHeadword = playButton.getAttribute("data-audio-headword");
        var headword = audioHeadword
            ? decodeURIComponent(audioHeadword) : playButton.getAttribute("data-headword");
        var gender = playButton.getAttribute("data-gender");
        if (headword) {
            playAudio(headword, gender);
            event.preventDefault();
            return false;
        }
    }

    var otherButton = event.target.closest(".dpd-button");
    if (otherButton && otherButton.getAttribute("data-target")) {
        const target_id = otherButton.getAttribute("data-target");
        var target = document.getElementById(target_id);
        if (target) {
            // The webapp sends panel contents separately (app.js).
            if (window.openPanels) {
                window.openPanels([target]);
            }
            let oneButtonToggleEnabled = false;
            try {
                oneButtonToggleEnabled = localStorage.getItem("one-button-toggle") === "true";
            } catch (e) {
                console.log("LocalStorage is not available.");
            }

            if (oneButtonToggleEnabled) {
                 var allButtons = document.querySelectorAll('.dpd-button');
                allButtons.forEach(function (button) {
                    if (button !== otherButton) {
                        button.classList.remove("active");
                    }
                });

                var allContentAreas = document.querySelectorAll('.content');
                allContentAreas.forEach(function (contentArea) {
                    if (contentArea !== target && !contentArea.classList.contains("summary")) {
                        contentArea.classList.add("hidden");
                    }
                });

                if (!target.classList.contains('summary')) {
                    target.classList.toggle("hidden");
                }
            } else {
                target.classList.toggle("hidden");
            }

            // An opened section can start below the visible area of a scrolling pane.
            // openPanels fills the panel synchronously, so its content is already in place.
            if (!target.classList.contains("hidden")) {
                target.scrollIntoView({ block: "nearest" });
            }

            if (otherButton.classList.contains("close")) {
                 var target_control = document.querySelector('a.dpd-button[data-target="' + target_id + '"]');
                if (target_control) {
                    target_control.classList.toggle("active");
                }
            } else {
                otherButton.classList.toggle("active");
            }
        }
        event.preventDefault();
    }
});
