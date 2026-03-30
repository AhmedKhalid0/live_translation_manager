(() => {
  // ../live_translation_manager/live_translation_manager/public/js/live_translation_manager.js
  console.log("LiveTranslationManager script loaded via hooks");
  if (typeof frappe === "undefined") {
    console.log("LiveTranslationManager: frappe not available, skipping initialization");
  } else {
    console.log("LiveTranslationManager: frappe is available, proceeding with initialization");
  }
  var LiveTranslationManager = class {
    constructor() {
      this.isTranslationMode = false;
      this.hasPermission = false;
      this.translationModal = null;
      this.init();
    }
    async init() {
      await this.checkPermissions();
      if (this.hasPermission) {
        this.addNavbarToggle();
        this.setupEventListeners();
        this.setupDOMObserver();
      }
    }
    setupDOMObserver() {
      const observer = new MutationObserver((mutations) => {
        let shouldCheckButton = false;
        mutations.forEach((mutation) => {
          if (mutation.type === "childList") {
            mutation.addedNodes.forEach((node) => {
              if (node.nodeType === 1) {
                if (node.matches && (node.matches(".navbar, .nav, header") || node.querySelector && node.querySelector(".navbar, .nav, header"))) {
                  shouldCheckButton = true;
                }
              }
            });
          }
        });
        if (shouldCheckButton && !document.querySelector("#translation-mode-toggle")) {
          setTimeout(() => this.createNavbarToggle(), 100);
        }
      });
      observer.observe(document.body, {
        childList: true,
        subtree: true
      });
      this.domObserver = observer;
    }
    async checkPermissions() {
      try {
        const response = await frappe.call({
          method: "live_translation_manager.api.check_user_translation_permission",
          callback: (r) => {
            if (r.message && r.message.has_permission) {
              this.hasPermission = true;
            }
          }
        });
      } catch (error) {
        console.error("Error checking translation permissions:", error);
      }
    }
    addNavbarToggle() {
      setTimeout(() => {
        this.createNavbarToggle();
      }, 500);
    }
    createNavbarToggle() {
      if (document.querySelector("#translation-mode-toggle")) {
        return;
      }
      let targetContainer = null;
      let insertMethod = "before";
      const languageSelector = document.querySelector(".language-selector-container, .navbar .language-selector, [data-language-selector]");
      if (languageSelector) {
        targetContainer = languageSelector;
        insertMethod = "after";
      }
      if (!targetContainer) {
        const userDropdown = document.querySelector('.navbar .dropdown-toggle[data-toggle="dropdown"], .navbar .user-menu, .navbar .dropdown-toggle');
        if (userDropdown) {
          targetContainer = userDropdown;
          insertMethod = "before";
        }
      }
      if (!targetContainer) {
        const navbarRight = document.querySelector(".navbar-nav.ml-auto, .navbar-nav.ms-auto, .navbar .navbar-nav:last-child, .navbar-right");
        if (navbarRight) {
          targetContainer = navbarRight;
          insertMethod = "append";
        }
      }
      if (!targetContainer) {
        const navbar = document.querySelector(".navbar, .nav, header nav");
        if (navbar) {
          targetContainer = navbar;
          insertMethod = "append";
        }
      }
      if (!targetContainer) {
        console.log("LiveTranslationManager: Navbar container not found, retrying...");
        setTimeout(() => this.createNavbarToggle(), 1e3);
        return;
      }
      const toggleButton = document.createElement("button");
      toggleButton.id = "translation-mode-toggle";
      toggleButton.className = "btn btn-sm btn-outline-primary me-2 ms-2";
      toggleButton.innerHTML = '<i class="fa fa-globe"></i> Translation';
      toggleButton.title = "Activate Translation Mode";
      toggleButton.style.cssText = "margin-left: 8px; margin-right: 8px; white-space: nowrap;";
      toggleButton.addEventListener("click", () => {
        this.toggleTranslationMode();
      });
      try {
        if (insertMethod === "before") {
          targetContainer.parentNode.insertBefore(toggleButton, targetContainer);
        } else if (insertMethod === "after") {
          if (targetContainer.nextSibling) {
            targetContainer.parentNode.insertBefore(toggleButton, targetContainer.nextSibling);
          } else {
            targetContainer.parentNode.appendChild(toggleButton);
          }
        } else if (insertMethod === "append") {
          targetContainer.appendChild(toggleButton);
        }
        console.log("LiveTranslationManager: Translation toggle button added to navbar");
      } catch (error) {
        console.error("LiveTranslationManager: Error adding button to navbar:", error);
        setTimeout(() => this.createNavbarToggle(), 1e3);
      }
    }
    async toggleTranslationMode() {
      this.isTranslationMode = !this.isTranslationMode;
      const toggleButton = document.querySelector("#translation-mode-toggle");
      if (this.isTranslationMode) {
        this.activateTranslationMode();
        toggleButton.innerHTML = '<i class="fa fa-globe"></i> Exit Translation';
        toggleButton.className = "btn btn-sm btn-success me-2";
        frappe.show_alert({
          message: __("Translation Mode Activated - Click on any text to translate"),
          indicator: "green"
        });
      } else {
        const autoApply = await this.checkAutoApplyPreference();
        this.deactivateTranslationMode();
        toggleButton.innerHTML = '<i class="fa fa-globe"></i> Translation Mode';
        toggleButton.className = "btn btn-sm btn-outline-primary me-2";
        if (autoApply) {
          await this.applyPendingTranslations();
        } else {
          frappe.show_alert({
            message: __("Translation Mode Deactivated"),
            indicator: "blue"
          });
        }
      }
    }
    activateTranslationMode() {
      document.body.classList.add("translation-mode-active");
      this.addTranslationModeCSS();
      this.makeElementsTranslatable();
    }
    deactivateTranslationMode() {
      document.body.classList.remove("translation-mode-active");
      this.removeTranslationIndicators();
    }
    addTranslationModeCSS() {
      if (document.querySelector("#translation-mode-css")) {
        return;
      }
      const css = `
			.translation-mode-active .translatable-element {
				position: relative;
				cursor: pointer;
				border: 1px dashed #8d99ae !important;
				background-color: rgba(248, 249, 250, 0.9) !important;
				transition: all 0.2s ease;
				box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
			}
			
			.translation-mode-active .translatable-element:hover {
				background-color: rgba(233, 236, 239, 0.95) !important;
				border-color: #6c757d !important;
				box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
			}
			
			.translation-mode-active .translatable-element::after {
				content: "\u270F\uFE0F";
				position: absolute;
				top: -8px;
				right: -8px;
				background: linear-gradient(135deg, #6c757d, #495057);
				color: white;
				border-radius: 50%;
				width: 18px;
				height: 18px;
				font-size: 10px;
				display: flex;
				align-items: center;
				justify-content: center;
				z-index: 1000;
				box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
				border: 2px solid white;
			}
			
			.translation-modal .modal-dialog {
				max-width: 650px;
			}
			
			.translation-modal .modal-content {
				border: none;
				border-radius: 8px;
				box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
			}
			
			.translation-modal .modal-header {
				background: linear-gradient(135deg, #f8f9fa, #e9ecef);
				border-bottom: 1px solid #dee2e6;
				border-radius: 8px 8px 0 0;
				padding: 1.25rem 1.5rem;
			}
			
			.translation-modal .modal-title {
				color: #495057;
				font-weight: 600;
				font-size: 1.1rem;
			}
			
			.translation-modal .modal-title i {
				color: #6c757d;
				margin-right: 8px;
			}
			
			.translation-modal .modal-body {
				padding: 1.5rem;
				background-color: #ffffff;
			}
			
			.translation-modal .form-group {
				margin-bottom: 1.25rem;
			}
			
			.translation-modal .form-group label {
				color: #495057;
				font-weight: 500;
				margin-bottom: 0.5rem;
				font-size: 0.9rem;
			}
			
			.translation-modal textarea {
				min-height: 85px;
				border: 1px solid #ced4da;
				border-radius: 6px;
				padding: 0.75rem;
				font-size: 0.9rem;
				transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
			}
			
			.translation-modal textarea:focus {
				border-color: #8d99ae;
				box-shadow: 0 0 0 0.2rem rgba(141, 153, 174, 0.25);
			}
			
			.translation-modal .modal-footer {
				background-color: #f8f9fa;
				border-top: 1px solid #dee2e6;
				border-radius: 0 0 8px 8px;
				padding: 1rem 1.5rem;
			}
			
			.translation-modal .btn {
				border-radius: 6px;
				font-weight: 500;
				padding: 0.5rem 1rem;
				font-size: 0.9rem;
				transition: all 0.15s ease-in-out;
			}
			
			.translation-modal .btn-secondary {
				background-color: #6c757d;
				border-color: #6c757d;
				color: white;
			}
			
			.translation-modal .btn-secondary:hover {
				background-color: #5a6268;
				border-color: #545b62;
			}
			
			.translation-modal .btn-info {
				background-color: #8d99ae;
				border-color: #8d99ae;
				color: white;
			}
			
			.translation-modal .btn-info:hover {
				background-color: #7a8699;
				border-color: #6f7d8f;
			}
			
			.translation-modal .btn-primary {
				background: linear-gradient(135deg, #495057, #6c757d);
				border-color: #495057;
				color: white;
			}
			
			.translation-modal .btn-primary:hover {
				background: linear-gradient(135deg, #3d4449, #5a6268);
				border-color: #3d4449;
				transform: translateY(-1px);
				box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
			}
			
			.translation-modal .close {
				color: #6c757d;
				opacity: 0.7;
				font-size: 1.5rem;
				font-weight: 300;
			}
			
			.translation-modal .close:hover {
				color: #495057;
				opacity: 1;
			}
		`;
      const style = document.createElement("style");
      style.id = "translation-mode-css";
      style.textContent = css;
      document.head.appendChild(style);
    }
    makeElementsTranslatable() {
      const selectors = [
        "label:not(.no-translate)",
        "button:not(.no-translate)",
        "[data-label]:not(.no-translate)",
        ".btn:not(.no-translate)",
        "h1:not(.no-translate)",
        "h2:not(.no-translate)",
        "h3:not(.no-translate)",
        "h4:not(.no-translate)",
        "h5:not(.no-translate)",
        "h6:not(.no-translate)",
        ".form-control[placeholder]:not(.no-translate)",
        ".control-label:not(.no-translate)",
        ".page-title:not(.no-translate)",
        ".sidebar-item-label:not(.no-translate)",
        ".menu-item-label:not(.no-translate)",
        "[title]:not(.no-translate)",
        ".tab-link:not(.no-translate)",
        ".nav-link:not(.no-translate)"
      ];
      selectors.forEach((selector) => {
        const elements = document.querySelectorAll(selector);
        elements.forEach((element) => {
          this.makeElementTranslatable(element);
        });
      });
    }
    makeElementTranslatable(element) {
      if (element.classList.contains("translatable-element") || element.closest(".navbar") || element.closest("#translation-mode-toggle") || element.closest(".translation-modal")) {
        return;
      }
      const textContent = this.getTranslatableText(element);
      if (!textContent || textContent.trim().length < 2) {
        return;
      }
      element.classList.add("translatable-element");
      element.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        this.openTranslationModal(element, textContent);
      });
    }
    getTranslatableText(element) {
      if (element.hasAttribute("placeholder")) {
        return element.getAttribute("placeholder");
      } else if (element.hasAttribute("title")) {
        return element.getAttribute("title");
      } else if (element.hasAttribute("data-label")) {
        return element.getAttribute("data-label");
      } else {
        let text = "";
        for (let node of element.childNodes) {
          if (node.nodeType === Node.TEXT_NODE) {
            text += node.textContent;
          }
        }
        return text.trim() || element.textContent.trim();
      }
    }
    removeTranslationIndicators() {
      const translatableElements = document.querySelectorAll(".translatable-element");
      translatableElements.forEach((element) => {
        element.classList.remove("translatable-element");
        const newElement = element.cloneNode(true);
        element.parentNode.replaceChild(newElement, element);
      });
    }
    async openTranslationModal(element, sourceText) {
      const currentLang = frappe.boot.lang || "en";
      const targetLangName = this.getLanguageName(currentLang);
      let actualSourceText = sourceText;
      let currentTranslation = "";
      let isReverseMode = false;
      if (currentLang !== "en") {
        try {
          const reverseResponse = await frappe.call({
            method: "live_translation_manager.api.reverse_translation_lookup",
            args: {
              translated_text: sourceText,
              language_code: currentLang
            }
          });
          if (reverseResponse.message && reverseResponse.message.exists) {
            actualSourceText = reverseResponse.message.source_text;
            currentTranslation = reverseResponse.message.translation;
            isReverseMode = true;
          }
        } catch (error) {
          console.log("Reverse lookup failed, treating as English source:", error);
        }
      }
      const modalHTML = `
			<div class="modal fade translation-modal" id="translationModal" tabindex="-1" role="dialog">
				<div class="modal-dialog" role="document">
					<div class="modal-content">
						<div class="modal-header">
							<h5 class="modal-title">
								<i class="fa fa-language"></i> ${__("Live Translation Manager")}
								<small class="text-muted ml-2">${__("English")} \u2192 ${targetLangName}</small>
							</h5>
							<button type="button" class="close" data-dismiss="modal">
								<span>&times;</span>
							</button>
						</div>
						<div class="modal-body">
							<div class="form-group">
								<label>${__("Source Text (English)")}</label>
								<textarea class="form-control" id="sourceText" readonly>${frappe.utils.escape_html(actualSourceText)}</textarea>
							</div>
							<div class="form-group">
								<label>${__("Current Translation")} (${targetLangName})</label>
								<textarea class="form-control" id="currentTranslation" readonly placeholder="${__("Loading current translation...")}">${isReverseMode ? frappe.utils.escape_html(currentTranslation) : ""}</textarea>
							</div>
							<div class="form-group">
								<label>${__("New Translation")} (${targetLangName})</label>
								<textarea class="form-control" id="newTranslation" placeholder="${__("Enter your translation in")} ${targetLangName}..."></textarea>
							</div>
						</div>
						<div class="modal-footer">
							<div class="d-flex justify-content-between align-items-center w-100">
								<small class="text-muted">
									Powered by <a href="https://codenextai.com" target="_blank" style="color: #6c757d; text-decoration: none;">codenextai.com</a>
								</small>
								<div>
									<button type="button" class="btn btn-secondary" data-dismiss="modal">${__("Cancel")}</button>
									<button type="button" class="btn btn-info" id="syncTranslations">${__("Sync to Apps")}</button>
									<button type="button" class="btn btn-primary" id="saveTranslation">${__("Save Translation")}</button>
								</div>
							</div>
						</div>
					</div>
				</div>
			</div>
		`;
      const existingModal = document.querySelector("#translationModal");
      if (existingModal) {
        existingModal.remove();
      }
      document.body.insertAdjacentHTML("beforeend", modalHTML);
      if (!isReverseMode) {
        this.loadCurrentTranslation(actualSourceText);
      }
      this.setupModalEvents(element, actualSourceText);
      $("#translationModal").modal("show");
    }
    getLanguageName(langCode) {
      const languageNames = {
        "ar": "\u0627\u0644\u0639\u0631\u0628\u064A\u0629",
        "en": "English",
        "es": "Espa\xF1ol",
        "fr": "Fran\xE7ais",
        "de": "Deutsch",
        "it": "Italiano",
        "pt": "Portugu\xEAs",
        "ru": "\u0420\u0443\u0441\u0441\u043A\u0438\u0439",
        "zh": "\u4E2D\u6587",
        "ja": "\u65E5\u672C\u8A9E",
        "ko": "\uD55C\uAD6D\uC5B4",
        "hi": "\u0939\u093F\u0928\u094D\u0926\u0940",
        "tr": "T\xFCrk\xE7e",
        "nl": "Nederlands",
        "sv": "Svenska",
        "da": "Dansk",
        "no": "Norsk",
        "fi": "Suomi",
        "pl": "Polski",
        "cs": "\u010Ce\u0161tina",
        "sk": "Sloven\u010Dina",
        "hu": "Magyar",
        "ro": "Rom\xE2n\u0103",
        "bg": "\u0411\u044A\u043B\u0433\u0430\u0440\u0441\u043A\u0438",
        "hr": "Hrvatski",
        "sr": "\u0421\u0440\u043F\u0441\u043A\u0438",
        "sl": "Sloven\u0161\u010Dina",
        "et": "Eesti",
        "lv": "Latvie\u0161u",
        "lt": "Lietuvi\u0173",
        "uk": "\u0423\u043A\u0440\u0430\u0457\u043D\u0441\u044C\u043A\u0430",
        "be": "\u0411\u0435\u043B\u0430\u0440\u0443\u0441\u043A\u0430\u044F",
        "mk": "\u041C\u0430\u043A\u0435\u0434\u043E\u043D\u0441\u043A\u0438",
        "sq": "Shqip",
        "mt": "Malti",
        "ga": "Gaeilge",
        "cy": "Cymraeg",
        "eu": "Euskera",
        "ca": "Catal\xE0",
        "gl": "Galego",
        "is": "\xCDslenska",
        "fo": "F\xF8royskt",
        "kl": "Kalaallisut"
      };
      return languageNames[langCode] || langCode.toUpperCase();
    }
    async loadCurrentTranslation(sourceText) {
      try {
        const currentLang = frappe.boot.lang || "en";
        const response = await frappe.call({
          method: "live_translation_manager.api.get_translation",
          args: {
            source_text: sourceText,
            language_code: currentLang === "en" ? null : currentLang
          }
        });
        if (response.message) {
          const currentTranslationField = document.querySelector("#currentTranslation");
          const newTranslationField = document.querySelector("#newTranslation");
          if (response.message.exists) {
            currentTranslationField.value = response.message.translation;
            newTranslationField.value = response.message.translation;
          } else {
            currentTranslationField.value = __("No translation found");
            newTranslationField.value = "";
          }
        }
      } catch (error) {
        console.error("Error loading current translation:", error);
        document.querySelector("#currentTranslation").value = __("Error loading translation");
      }
    }
    setupModalEvents(element, sourceText) {
      const saveButton = document.querySelector("#saveTranslation");
      const syncButton = document.querySelector("#syncTranslations");
      const newTranslationField = document.querySelector("#newTranslation");
      setTimeout(() => {
        newTranslationField.focus();
      }, 500);
      saveButton.addEventListener("click", () => {
        this.saveTranslation(element, sourceText);
      });
      syncButton.addEventListener("click", () => {
        this.syncTranslationsToApps();
      });
      newTranslationField.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && e.ctrlKey) {
          this.saveTranslation(element, sourceText);
        }
      });
    }
    async saveTranslation(element, sourceText) {
      const newTranslation = document.querySelector("#newTranslation").value.trim();
      if (!newTranslation) {
        frappe.msgprint(__("Please enter a translation"));
        return;
      }
      const saveButton = document.querySelector("#saveTranslation");
      const originalText = saveButton.textContent;
      saveButton.textContent = __("Saving...");
      saveButton.disabled = true;
      try {
        const currentLang = frappe.boot.lang || "en";
        const response = await frappe.call({
          method: "live_translation_manager.api.save_translation",
          args: {
            source_text: sourceText,
            translated_text: newTranslation,
            language_code: currentLang === "en" ? null : currentLang
          }
        });
        if (response.message && response.message.status === "success") {
          this.updateElementText(element, newTranslation);
          const currentTranslationField = document.querySelector("#currentTranslation");
          currentTranslationField.value = newTranslation;
          $("#translationModal").modal("hide");
          try {
            await frappe.call({
              method: "live_translation_manager.api.clear_translation_cache",
              args: {
                language_code: currentLang
              }
            });
            this.updateAllMatchingElements(sourceText, newTranslation);
          } catch (error) {
            console.log("Cache clearing failed, but translation was saved");
          }
          const appInfo = response.message.target_app ? ` to ${response.message.target_app.toUpperCase()}` : "";
          frappe.show_alert({
            message: __("Translation saved successfully") + appInfo + ". Changes applied instantly.",
            indicator: "green"
          });
        }
      } catch (error) {
        console.error("Error saving translation:", error);
        frappe.msgprint(__("Error saving translation. Please try again."));
      } finally {
        saveButton.textContent = originalText;
        saveButton.disabled = false;
      }
    }
    async syncTranslationsToApps() {
      const syncButton = document.querySelector("#syncTranslations");
      const originalText = syncButton.textContent;
      syncButton.textContent = __("Syncing...");
      syncButton.disabled = true;
      try {
        const currentLang = frappe.boot.lang || "en";
        const response = await frappe.call({
          method: "live_translation_manager.api.sync_translations_to_apps",
          args: {
            language_code: currentLang === "en" ? null : currentLang
          }
        });
        if (response.message && response.message.status === "success") {
          try {
            await frappe.call({
              method: "live_translation_manager.api.clear_translation_cache",
              args: {
                language_code: currentLang
              }
            });
          } catch (error) {
            console.log("Cache clearing failed, but sync was successful");
          }
          frappe.show_alert({
            message: __("Translations synced successfully to all apps") + ". Changes applied instantly.",
            indicator: "green"
          });
        }
      } catch (error) {
        console.error("Error syncing translations:", error);
        frappe.msgprint(__("Error syncing translations. Please try again."));
      } finally {
        syncButton.textContent = originalText;
        syncButton.disabled = false;
      }
    }
    updateElementText(element, newTranslation) {
      if (element.hasAttribute("placeholder")) {
        element.setAttribute("placeholder", newTranslation);
      } else if (element.hasAttribute("title")) {
        element.setAttribute("title", newTranslation);
      } else if (element.hasAttribute("data-label")) {
        element.setAttribute("data-label", newTranslation);
      } else {
        for (let node of element.childNodes) {
          if (node.nodeType === Node.TEXT_NODE && node.textContent.trim()) {
            node.textContent = newTranslation;
            break;
          }
        }
        if (!element.querySelector("*")) {
          element.textContent = newTranslation;
        }
      }
    }
    updateAllMatchingElements(sourceText, newTranslation) {
      const allElements = document.querySelectorAll("*");
      allElements.forEach((element) => {
        if (["SCRIPT", "STYLE", "META", "LINK", "HEAD"].includes(element.tagName)) {
          return;
        }
        let elementText = "";
        let updateMethod = "";
        if (element.hasAttribute("placeholder") && element.getAttribute("placeholder").trim() === sourceText) {
          elementText = element.getAttribute("placeholder");
          updateMethod = "placeholder";
        } else if (element.hasAttribute("title") && element.getAttribute("title").trim() === sourceText) {
          elementText = element.getAttribute("title");
          updateMethod = "title";
        } else if (element.hasAttribute("data-label") && element.getAttribute("data-label").trim() === sourceText) {
          elementText = element.getAttribute("data-label");
          updateMethod = "data-label";
        } else {
          let directText = "";
          for (let node of element.childNodes) {
            if (node.nodeType === Node.TEXT_NODE) {
              directText += node.textContent;
            }
          }
          if (directText.trim() === sourceText) {
            elementText = directText.trim();
            updateMethod = "textContent";
          }
        }
        if (elementText && elementText.trim() === sourceText) {
          switch (updateMethod) {
            case "placeholder":
              element.setAttribute("placeholder", newTranslation);
              break;
            case "title":
              element.setAttribute("title", newTranslation);
              break;
            case "data-label":
              element.setAttribute("data-label", newTranslation);
              break;
            case "textContent":
              for (let node of element.childNodes) {
                if (node.nodeType === Node.TEXT_NODE && node.textContent.trim()) {
                  node.textContent = newTranslation;
                  break;
                }
              }
              if (!element.querySelector("*")) {
                element.textContent = newTranslation;
              }
              break;
          }
          element.style.transition = "background-color 0.3s ease";
          element.style.backgroundColor = "rgba(40, 167, 69, 0.2)";
          setTimeout(() => {
            element.style.backgroundColor = "";
          }, 1e3);
        }
      });
    }
    setupEventListeners() {
      $(document).on("page-change", () => {
        if (this.isTranslationMode) {
          setTimeout(() => {
            this.makeElementsTranslatable();
          }, 1e3);
        }
      });
      const observer = new MutationObserver((mutations) => {
        if (this.isTranslationMode) {
          mutations.forEach((mutation) => {
            mutation.addedNodes.forEach((node) => {
              if (node.nodeType === Node.ELEMENT_NODE) {
                setTimeout(() => {
                  const newElements = node.querySelectorAll("label, button, [data-label], .btn, h1, h2, h3, h4, h5, h6");
                  newElements.forEach((element) => {
                    this.makeElementTranslatable(element);
                  });
                }, 100);
              }
            });
          });
        }
      });
      observer.observe(document.body, {
        childList: true,
        subtree: true
      });
    }
    async checkAutoApplyPreference() {
      try {
        const userPreference = localStorage.getItem("live_translation_auto_apply");
        if (userPreference !== null) {
          return userPreference === "true";
        }
        return new Promise((resolve) => {
          frappe.confirm(
            __("Do you want to automatically apply all pending translations when turning off translation mode?<br><br>This will sync your changes to the system immediately."),
            () => {
              localStorage.setItem("live_translation_auto_apply", "true");
              resolve(true);
            },
            () => {
              localStorage.setItem("live_translation_auto_apply", "false");
              resolve(false);
            },
            __("Auto-Apply Translations"),
            __("Yes, Apply Automatically"),
            __("No, Ask Me Later")
          );
        });
      } catch (error) {
        console.error("Error checking auto-apply preference:", error);
        return false;
      }
    }
    async applyPendingTranslations() {
      var _a;
      try {
        frappe.show_alert({
          message: __("Applying pending translations..."),
          indicator: "orange"
        });
        const response = await frappe.call({
          method: "live_translation_manager.api.apply_pending_translations",
          freeze: true,
          freeze_message: __("Applying translations...")
        });
        if (response.message && response.message.status === "success") {
          const appliedApps = response.message.applied_apps || [];
          const appsList = appliedApps.length > 0 ? appliedApps.join(", ") : __("No apps");
          frappe.show_alert({
            message: __("Translations applied successfully to: {0}", [appsList]) + ". Changes applied instantly.",
            indicator: "green"
          });
        } else {
          frappe.show_alert({
            message: __("Error applying translations: {0}", [((_a = response.message) == null ? void 0 : _a.message) || "Unknown error"]),
            indicator: "red"
          });
        }
      } catch (error) {
        console.error("Error applying pending translations:", error);
        frappe.show_alert({
          message: __("Error applying translations: {0}", [error.message || "Unknown error"]),
          indicator: "red"
        });
      }
    }
  };
  console.log("Live Translation Manager script loaded");
  function initializeLiveTranslationManager() {
    if (typeof frappe !== "undefined") {
      console.log("LiveTranslationManager: frappe is available, proceeding with initialization");
      if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => {
          new LiveTranslationManager();
        });
      } else {
        new LiveTranslationManager();
      }
    } else {
      console.log("LiveTranslationManager: frappe not available, waiting...");
      const checkFrappe = setInterval(() => {
        if (typeof frappe !== "undefined") {
          clearInterval(checkFrappe);
          console.log("LiveTranslationManager: frappe is now available, initializing...");
          new LiveTranslationManager();
        }
      }, 100);
    }
  }
  initializeLiveTranslationManager();
  if (typeof frappe !== "undefined") {
    frappe.router && frappe.router.on("change", () => {
      setTimeout(() => {
        if (!document.querySelector("#translation-mode-toggle")) {
          console.log("LiveTranslationManager: Reinitializing after route change");
          new LiveTranslationManager();
        }
      }, 500);
    });
    $(document).on("app_ready", () => {
      setTimeout(() => {
        if (!document.querySelector("#translation-mode-toggle")) {
          console.log("LiveTranslationManager: Initializing after app ready");
          new LiveTranslationManager();
        }
      }, 1e3);
    });
  }
})();
//# sourceMappingURL=live_translation_manager.bundle.2HJUE3NA.js.map
