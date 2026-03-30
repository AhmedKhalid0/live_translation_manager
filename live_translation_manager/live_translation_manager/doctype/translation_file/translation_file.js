frappe.ui.form.on('Translation File', {
	refresh: function(frm) {
		// Add custom buttons
		if (frm.doc.status === 'Active' && frm.doc.translation_file) {
			frm.add_custom_button(__('Apply Translations'), function() {
				apply_translations(frm);
			}, __('Actions'));
		}
		
		if (frm.doc.translation_file) {
			frm.add_custom_button(__('Preview File'), function() {
				preview_translation_file(frm);
			}, __('Actions'));
		}
		
		// Add refresh stats button
		frm.add_custom_button(__('Refresh Stats'), function() {
			refresh_translation_stats(frm);
		}, __('Actions'));
	},
	
	translation_file: function(frm) {
		// Auto-refresh stats when file is uploaded
		if (frm.doc.translation_file) {
			setTimeout(() => {
				frm.reload_doc();
			}, 1000);
		}
	},
	
	status: function(frm) {
		// Warn when changing status
		if (frm.doc.status === 'Active') {
			frappe.msgprint({
				title: __('Status Changed'),
				message: __('This translation file is now active. You can apply it to the system.'),
				indicator: 'green'
			});
		}
	}
});

function apply_translations(frm) {
	frappe.confirm(
		__('Are you sure you want to apply these translations? This will update the system translations.'),
		function() {
			frappe.call({
				method: 'live_translation_manager.live_translation_manager.doctype.translation_file.translation_file.apply_translation_file',
				args: {
					name: frm.doc.name
				},
				callback: function(r) {
					if (r.message && r.message.status === 'success') {
						frappe.msgprint({
							title: __('Success'),
							message: r.message.message,
							indicator: 'green'
						});
						frm.reload_doc();
					}
				}
			});
		}
	);
}

function preview_translation_file(frm) {
	if (!frm.doc.translation_file) {
		frappe.msgprint(__('No translation file uploaded'));
		return;
	}
	
	// Open the file in a new window for preview
	window.open(frm.doc.translation_file, '_blank');
}

function refresh_translation_stats(frm) {
	frappe.call({
		method: 'live_translation_manager.live_translation_manager.doctype.translation_file.translation_file.get_translation_stats',
		callback: function(r) {
			if (r.message) {
				let stats_html = '<div class="translation-stats">';
				stats_html += '<h4>Translation File Statistics</h4>';
				stats_html += '<table class="table table-bordered">';
				stats_html += '<tr><th>Status</th><th>Count</th><th>Total Translations</th></tr>';
				
				r.message.forEach(function(stat) {
					stats_html += `<tr>
						<td>${stat.status}</td>
						<td>${stat.count}</td>
						<td>${stat.total_translations || 0}</td>
					</tr>`;
				});
				
				stats_html += '</table></div>';
				
				frappe.msgprint({
					title: __('Translation Statistics'),
					message: stats_html,
					wide: true
				});
			}
		}
	});
}