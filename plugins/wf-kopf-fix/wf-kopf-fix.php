<?php
/**
 * Plugin Name: Wiesi Factory Kopf fixieren
 * Description: Hält den Kopfbereich (Logo, Suche, Konto, Warenkorb, Menü) am Handy und Tablet auf Startseite, Shop und Kategorien beim Scrollen oben fest. Auf Produktseiten nicht, dort zählt der Platz. Am PC ist er bereits fixiert.
 * Version: 1.0.0
 * Author: Wiesi Factory
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* Nur Übersichtsseiten: Startseite, Shop (samt Produktsuche), Kategorien und die Markenauswahl.
 * "shop" steht zusätzlich als Seite da, falls sie nicht als WooCommerce-Shopseite eingestellt ist. */
function wf_kopf_fix_aktiv() {
	return is_front_page()
		|| is_page( array( 'shop', 'dekore-fuer-dein-bike' ) )
		|| ( function_exists( 'is_shop' ) && ( is_shop() || is_product_taxonomy() ) );
}

/* Die Startseiten-Styles setzen .oben bis 860 px auf position:relative.
 * Das offene Menü wird auf die Bildschirmhöhe begrenzt und scrollt in sich,
 * sonst wären die unteren Einträge bei fixiertem Kopf nicht erreichbar. */
add_action(
	'wp_head',
	function () {
		if ( ! wf_kopf_fix_aktiv() ) {
			return;
		}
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
