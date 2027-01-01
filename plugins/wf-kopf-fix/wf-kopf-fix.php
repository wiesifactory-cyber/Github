<?php
/**
 * Plugin Name: Wiesi Factory Kopf fixieren
 * Description: Hält den Kopfbereich (Logo, Suche, Konto, Warenkorb, Menü) auch am Handy und Tablet beim Scrollen oben fest. Am PC ist er bereits fixiert.
 * Version: 1.0.0
 * Author: Wiesi Factory
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* Die Startseiten-Styles setzen .oben bis 860 px auf position:relative.
 * Das offene Menü wird auf die Bildschirmhöhe begrenzt und scrollt in sich,
 * sonst wären die unteren Einträge bei fixiertem Kopf nicht erreichbar. */
add_action(
	'wp_head',
	function () {
		?>
<style id="wf-kopf-fix">
@media (max-width:860px){
	html body #wf-start .oben:not(#x){position:sticky;top:0;z-index:50}
	html body #wf-start .oben:not(#x) .feld{max-height:calc(100vh - 99px);max-height:calc(100dvh - 99px);overflow-y:auto;overscroll-behavior:contain}
}
@media (min-width:601px) and (max-width:782px){
	html body.admin-bar #wf-start .oben:not(#x){top:46px}
}
@media (min-width:783px) and (max-width:860px){
	html body.admin-bar #wf-start .oben:not(#x){top:32px}
}
</style>
		<?php
	},
	100
);
