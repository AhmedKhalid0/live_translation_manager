import frappe

def get_translation_manager_js():
    """Return the JavaScript code for LiveTranslationManager"""
    return """
    <script>
    console.log('LiveTranslationManager loaded via utils');
    // Initialize LiveTranslationManager when DOM is ready
    $(document).ready(function() {
        if (typeof LiveTranslationManager !== 'undefined') {
            window.liveTranslationManager = new LiveTranslationManager();
        }
    });
    </script>
    """