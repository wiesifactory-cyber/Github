<?php
/**
 * Plugin Name: Wiesi Factory Folien-Licht
 * Description: Verschiebbare Studioleuchte im Produktbild, sobald Full Chrome, Full Holo, Holo Flakes oder Gold Flakes gewählt ist. Baut auf der vorhandenen Folien-Vorschau auf.
 * Version: 1.0.0
 * Author: Wiesi Factory
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* true  = nur sichtbar, wenn die Adresse ?licht=vorschau enthält (zum Testen)
 * false = für alle Besucher sichtbar */
if ( ! defined( 'WF_LICHT_NUR_VORSCHAU' ) ) {
	define( 'WF_LICHT_NUR_VORSCHAU', true );
}

/* Inline im Footer, damit das Skript vor dem ersten Zeichnen der Folien-Vorschau bereit ist. */
add_action(
	'wp_footer',
	function () {
		if ( ! function_exists( 'is_product' ) || ! is_product() ) {
			return;
		}
		$css = file_get_contents( __DIR__ . '/licht.css' );
		$js  = file_get_contents( __DIR__ . '/licht.js' );
		if ( ! $css || ! $js ) {
			return;
		}
		echo '<style id="wfl-css">' . $css . '</style>'; // phpcs:ignore WordPress.Security.EscapeOutput
		echo '<script id="wfl-js">window.WFL_VORSCHAU=' . ( WF_LICHT_NUR_VORSCHAU ? 'true' : 'false' ) . ';' . $js . '</script>'; // phpcs:ignore WordPress.Security.EscapeOutput
	},
	999
);
