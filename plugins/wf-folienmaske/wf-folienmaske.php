<?php
/**
 * Plugin Name: Wiesi Factory Folienmaske
 * Description: Korrigierte Schriftmasken für die Folien-Vorschau im Semi-Custom-Konfigurator (Bike- und Layout-Bilder). Ausschalten stellt die ursprünglichen Masken wieder her.
 * Version: 1.2.1
 * Author: Wiesi Factory
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

/* Das Vorschau-Skript lädt seine Masken mit lade(UP + u). Für die Bögen in dieser Liste wird die Datei aus diesem Plugin genommen.
   Die älteren Fassungen derselben Nummer bleiben liegen, weil zwischengespeicherte Seiten sie noch aufrufen können. */
function wf_folienmaske_ersetzen( $html ) {
	$neu = array();
	$boegen = array(
		'schrift' => array( '1', '2', '3', '4', '5', '6', '7-v2', '8', '11' ),   // Bike-Bilder
		'layout'  => array( '1-v3', '5-v3', '7-v3', '9-v3', '10-v3' ),   // Layout-Bilder
	);
	foreach ( $boegen as $art => $liste ) {
		foreach ( $liste as $alt ) {
			foreach ( array( '-v5', '-v4', '-v3' ) as $fassung ) {   // die neueste vorhandene Fassung
				$datei = 'wf-folie-' . $art . '-' . (int) $alt . $fassung . '.webp';
				if ( is_readable( __DIR__ . '/' . $datei ) ) {
					$neu[ 'wf-folie-' . $art . '-' . $alt . '.webp' ] = wp_make_link_relative( plugins_url( $datei, __FILE__ ) );   // gleiche Domain, sonst sperrt der Browser das Auslesen der Pixel
					break;
				}
			}
		}
	}
	return $neu ? str_replace( 'lade(UP + u)', 'lade((' . wp_json_encode( $neu ) . ')[u] || UP + u)', $html ) : $html;
}

add_action( 'template_redirect', function () {
	if ( function_exists( 'is_product' ) && is_product() ) { ob_start( 'wf_folienmaske_ersetzen' ); }
}, 20 );
