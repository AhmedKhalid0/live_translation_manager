import frappe

def boot_session(bootinfo):
    """Add LiveTranslationManager to boot session"""
    bootinfo["LiveTranslationManager"] = {
        "enabled": True,
        "has_permission": frappe.has_permission("Translation")
    }

def on_session_creation(login_manager):
    """Called when a new session is created"""
    frappe.log_error("Session created, LiveTranslationManager should be available", "LiveTranslationManager")

def extend_bootinfo(bootinfo):
    """Extend bootinfo to include LiveTranslationManager JavaScript"""
    bootinfo.setdefault("include_js", [])
    bootinfo["include_js"].append("/assets/live_translation_manager/js/live_translation_manager.js")