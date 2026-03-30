import frappe

def get_context(context):
    context.title = "Test Live Translation Manager"
    context.include_js = ["/assets/live_translation_manager/js/live_translation_manager.js"]
    return context