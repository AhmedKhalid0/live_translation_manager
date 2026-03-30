import os
import shutil
import frappe
from frappe.utils import get_bench_path


def sync_translations_to_original_apps(language_code='ar'):
    """
    Sync translations from live_translation_manager back to original app directories
    This ensures portability when transferring the app to other Frappe projects
    """
    try:
        bench_path = get_bench_path()
        live_translation_path = os.path.join(
            bench_path, 'apps', 'live_translation_manager', 
            'live_translation_manager', 'translations'
        )
        
        apps_to_sync = ['frappe', 'erpnext', 'hrms']
        synced_files = []
        errors = []
        
        for app_name in apps_to_sync:
            try:
                # Source path in live_translation_manager
                source_dir = os.path.join(live_translation_path, app_name)
                
                # Target path in original app
                target_dir = os.path.join(bench_path, 'apps', app_name, app_name, 'translations')
                
                # Check if source directory exists
                if not os.path.exists(source_dir):
                    frappe.log_error(f"Source directory not found: {source_dir}", "Translation Sync")
                    continue
                
                # Check if target app exists
                if not os.path.exists(os.path.join(bench_path, 'apps', app_name)):
                    frappe.log_error(f"Target app not found: {app_name}", "Translation Sync")
                    continue
                
                # Create target directory if it doesn't exist
                if not os.path.exists(target_dir):
                    os.makedirs(target_dir, exist_ok=True)
                
                # Sync all CSV files
                for filename in os.listdir(source_dir):
                    if filename.endswith('.csv'):
                        source_file = os.path.join(source_dir, filename)
                        target_file = os.path.join(target_dir, filename)
                        
                        # Copy file
                        shutil.copy2(source_file, target_file)
                        synced_files.append(f"{app_name}/{filename}")
                        
                        frappe.logger().info(f"Synced {filename} to {app_name}")
                
            except Exception as e:
                error_msg = f"Error syncing {app_name}: {str(e)}"
                errors.append(error_msg)
                frappe.log_error(error_msg, "Translation Sync")
        
        # Log summary
        if synced_files:
            frappe.logger().info(f"Successfully synced {len(synced_files)} translation files")
        
        if errors:
            frappe.logger().error(f"Encountered {len(errors)} errors during sync")
        
        return {
            'status': 'success' if not errors else 'partial_success',
            'synced_files': synced_files,
            'errors': errors,
            'total_synced': len(synced_files)
        }
        
    except Exception as e:
        frappe.log_error(f"Critical error in sync_translations_to_original_apps: {str(e)}", "Translation Sync")
        return {
            'status': 'error',
            'error': str(e),
            'synced_files': [],
            'errors': [str(e)],
            'total_synced': 0
        }


def backup_original_translations(language_code='ar'):
    """
    Create backup of original translation files before syncing
    """
    try:
        bench_path = get_bench_path()
        apps_to_backup = ['frappe', 'erpnext', 'hrms']
        backup_dir = os.path.join(bench_path, 'translation_backups')
        
        # Create backup directory
        os.makedirs(backup_dir, exist_ok=True)
        
        backed_up_files = []
        
        for app_name in apps_to_backup:
            app_translations_dir = os.path.join(bench_path, 'apps', app_name, app_name, 'translations')
            
            if os.path.exists(app_translations_dir):
                app_backup_dir = os.path.join(backup_dir, app_name)
                os.makedirs(app_backup_dir, exist_ok=True)
                
                for filename in os.listdir(app_translations_dir):
                    if filename.endswith('.csv'):
                        source_file = os.path.join(app_translations_dir, filename)
                        backup_file = os.path.join(app_backup_dir, filename)
                        
                        shutil.copy2(source_file, backup_file)
                        backed_up_files.append(f"{app_name}/{filename}")
        
        return {
            'status': 'success',
            'backed_up_files': backed_up_files,
            'backup_location': backup_dir
        }
        
    except Exception as e:
        frappe.log_error(f"Error creating backup: {str(e)}", "Translation Backup")
        return {
            'status': 'error',
            'error': str(e)
        }


def get_sync_status():
    """
    Get the current sync status and statistics
    """
    try:
        bench_path = get_bench_path()
        live_translation_path = os.path.join(
            bench_path, 'apps', 'live_translation_manager', 
            'live_translation_manager', 'translations'
        )
        
        apps_status = {}
        
        for app_name in ['frappe', 'erpnext', 'hrms']:
            # Count files in live_translation_manager
            source_dir = os.path.join(live_translation_path, app_name)
            source_files = 0
            if os.path.exists(source_dir):
                source_files = len([f for f in os.listdir(source_dir) if f.endswith('.csv')])
            
            # Count files in original app
            target_dir = os.path.join(bench_path, 'apps', app_name, app_name, 'translations')
            target_files = 0
            if os.path.exists(target_dir):
                target_files = len([f for f in os.listdir(target_dir) if f.endswith('.csv')])
            
            apps_status[app_name] = {
                'source_files': source_files,
                'target_files': target_files,
                'in_sync': source_files == target_files,
                'app_exists': os.path.exists(os.path.join(bench_path, 'apps', app_name))
            }
        
        return {
            'status': 'success',
            'apps_status': apps_status,
            'total_apps': len(apps_status),
            'apps_in_sync': sum(1 for status in apps_status.values() if status['in_sync'])
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting sync status: {str(e)}", "Translation Sync Status")
        return {
            'status': 'error',
            'error': str(e)
        }


def schedule_translation_sync():
    """
    Function to be called by scheduler for automatic syncing
    """
    try:
        # Only sync if there are changes
        status = get_sync_status()
        
        if status['status'] == 'success':
            apps_out_of_sync = [
                app for app, info in status['apps_status'].items() 
                if not info['in_sync'] and info['app_exists']
            ]
            
            if apps_out_of_sync:
                frappe.logger().info(f"Auto-syncing translations for apps: {', '.join(apps_out_of_sync)}")
                result = sync_translations_to_original_apps()
                
                if result['status'] in ['success', 'partial_success']:
                    frappe.logger().info(f"Auto-sync completed: {result['total_synced']} files synced")
                else:
                    frappe.logger().error(f"Auto-sync failed: {result.get('error', 'Unknown error')}")
            else:
                frappe.logger().info("All translations are in sync, no action needed")
        
    except Exception as e:
        frappe.log_error(f"Error in scheduled translation sync: {str(e)}", "Translation Auto-Sync")


def validate_translation_integrity():
    """
    Validate that all translation files are properly formatted and accessible
    """
    try:
        bench_path = get_bench_path()
        live_translation_path = os.path.join(
            bench_path, 'apps', 'live_translation_manager', 
            'live_translation_manager', 'translations'
        )
        
        validation_results = {}
        
        for app_name in ['frappe', 'erpnext', 'hrms']:
            app_dir = os.path.join(live_translation_path, app_name)
            
            if not os.path.exists(app_dir):
                validation_results[app_name] = {
                    'status': 'missing',
                    'files': [],
                    'errors': [f"Directory {app_dir} does not exist"]
                }
                continue
            
            files_status = []
            errors = []
            
            for filename in os.listdir(app_dir):
                if filename.endswith('.csv'):
                    file_path = os.path.join(app_dir, filename)
                    
                    try:
                        # Try to read the file
                        with open(file_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                            
                        files_status.append({
                            'filename': filename,
                            'status': 'valid',
                            'lines': len(lines),
                            'size': os.path.getsize(file_path)
                        })
                        
                    except Exception as e:
                        files_status.append({
                            'filename': filename,
                            'status': 'error',
                            'error': str(e)
                        })
                        errors.append(f"Error reading {filename}: {str(e)}")
            
            validation_results[app_name] = {
                'status': 'valid' if not errors else 'has_errors',
                'files': files_status,
                'errors': errors,
                'total_files': len(files_status)
            }
        
        return {
            'status': 'success',
            'validation_results': validation_results,
            'total_apps_validated': len(validation_results)
        }
        
    except Exception as e:
        frappe.log_error(f"Error validating translation integrity: {str(e)}", "Translation Validation")
        return {
            'status': 'error',
            'error': str(e)
        }