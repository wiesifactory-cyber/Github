<?php
/**
 * Plugin Name: Wiesi Factory Folienmaske
 * Description: Korrigierte Schriftmaske für die Folien-Vorschau (Buddy auf KTM EXC: Schriftzug WIESI am Tankspoiler). Ausschalten stellt die alte Maske wieder her.
 * Version: 1.0.0
 * Author: Wiesi Factory
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

/* Das Vorschau-Skript lädt seine Masken mit lade(UP + u). Nur für Maske 1 wird die Datei aus diesem Plugin genommen. */
function wf_folienmaske_ersetzen( $html ) {
	$url = plugins_url( 'wf-folie-schrift-1-v2.webp', __FILE__ );
	$url = wp_make_link_relative( $url );   // gleiche Domain, sonst sperrt der Browser das Auslesen der Pixel
	return str_replace( 'lade(UP + u)', "lade(u === 'wf-folie-schrift-1.webp' ? " . wp_json_encode( $url ) . ' : UP + u)', $html );
}

add_action( 'template_redirect', function () {
	if ( function_exists( 'is_product' ) && is_product() ) { ob_start( 'wf_folienmaske_ersetzen' ); }
}, 20 );
