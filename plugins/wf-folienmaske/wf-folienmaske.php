<?php
/**
 * Plugin Name: Wiesi Factory Folienmaske
 * Description: Korrigierte Schriftmasken für die Folien-Vorschau im Semi-Custom-Konfigurator (52 Kombinationen aus Design und Bike). Ausschalten stellt die ursprünglichen Masken wieder her.
 * Version: 1.1.0
 * Author: Wiesi Factory
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

/* Das Vorschau-Skript lädt seine Masken mit lade(UP + u). Für die Bögen in dieser Liste wird die Datei aus diesem Plugin genommen.
   wf-folie-schrift-1-v2.webp (Version 1.0.0) bleibt liegen, weil zwischengespeicherte Seiten sie noch aufrufen können. */
function wf_folienmaske_ersetzen( $html ) {
	$neu = array();
	foreach ( array( '1', '2', '3', '4', '5', '6', '7-v2', '8', '11' ) as $alt ) {
		$datei = 'wf-folie-schrift-' . (int) $alt . '-v3.webp';
		if ( is_readable( __DIR__ . '/' . $datei ) ) {
			$neu[ 'wf-folie-schrift-' . $alt . '.webp' ] = wp_make_link_relative( plugins_url( $datei, __FILE__ ) );   // gleiche Domain, sonst sperrt der Browser das Auslesen der Pixel
		}
	}
	return $neu ? str_replace( 'lade(UP + u)', 'lade((' . wp_json_encode( $neu ) . ')[u] || UP + u)', $html ) : $html;
}

add_action( 'template_redirect', function () {
	if ( function_exists( 'is_product' ) && is_product() ) { ob_start( 'wf_folienmaske_ersetzen' ); }
}, 20 );
