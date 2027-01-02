<?php
/**
 * Plugin Name: Wiesi Factory Zubehör-Vorschläge
 * Description: Schlägt im Warenkorb unter jedem Dekor passendes Zubehör zum gewählten Bike vor (Filzrakel, Sitzbezug, Verkleidung). Einstellungen und Zuordnung: WooCommerce → Zubehör-Vorschläge. Ausschalten: dort auf „Aus“ stellen oder das Plugin deaktivieren.
 * Version: 1.0.0
 * Author: Wiesi Factory
 * Requires Plugins: woocommerce
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const WF_ZUB_OPTION = 'wf_zubehoer';
const WF_ZUB_MAX    = 3;
const WF_ZUB_DEKORE = array( 151, 92 ); // 151 = Semi Custom, 92 = Full Custom.

/* ---------------------------------------------------------------------
 * 1) Einstellungen und Zuordnung
 * ------------------------------------------------------------------ */
function wf_zub_mode() {
	$o = get_option( WF_ZUB_OPTION, array() );
	return isset( $o['mode'] ) && in_array( $o['mode'], array( 'aus', 'admin', 'live' ), true ) ? $o['mode'] : 'admin';
}

function wf_zub_text() {
	$o = get_option( WF_ZUB_OPTION, array() );
	return ! empty( $o['text'] ) ? $o['text'] : (string) file_get_contents( __DIR__ . '/zuordnung.txt' );
}

function wf_zub_aktiv() {
	$m = wf_zub_mode();
	return 'live' === $m || ( 'admin' === $m && current_user_can( 'manage_woocommerce' ) );
}

/** Vergleichsform: Groß/Klein, Leerzeichen und Bindestriche spielen keine Rolle. */
function wf_zub_norm( $s ) {
	return preg_replace( '/[\s\-–—]+/u', '', mb_strtolower( trim( (string) $s ) ) );
}

/** "2018 – 2022", "ab 2018", "bis 2021", "2024", "alle" → array( von, bis ); sonst null. */
function wf_zub_jahre( $s ) {
	$s = mb_strtolower( trim( (string) $s ) );
	$j = '((?:19|20)\d{2})';
	if ( in_array( $s, array( 'alle', 'alle baujahre' ), true ) ) {
		return array( 0, 9999 );
	}
	if ( preg_match( "/^$j\s*[-–—]\s*$j$/u", $s, $m ) ) {
		return $m[1] <= $m[2] ? array( (int) $m[1], (int) $m[2] ) : null;
	}
	if ( preg_match( "/^ab\s+$j$/u", $s, $m ) ) {
		return array( (int) $m[1], 9999 );
	}
	if ( preg_match( "/^bis\s+$j$/u", $s, $m ) ) {
		return array( 0, (int) $m[1] );
	}
	return preg_match( "/^$j$/", $s, $m ) ? array( (int) $m[1], (int) $m[1] ) : null;
}

/** Liest die Liste. Ergebnis: array( Zeilen, Fehler ). */
function wf_zub_parse( $text ) {
	$rows = array();
	$err  = array();
	foreach ( preg_split( '/\R/u', $text ) as $n => $line ) {
		$line = trim( $line );
		if ( '' === $line || '#' === $line[0] ) {
			continue;
		}
		$p = array_map( 'trim', explode( '|', $line ) );
		$y = isset( $p[1] ) ? wf_zub_jahre( $p[1] ) : null;
		if ( count( $p ) < 4 || '' === $p[0] || ! $y || '' === $p[2] || ! ctype_digit( $p[3] ) || ( ! empty( $p[4] ) && 'auswahl' !== mb_strtolower( $p[4] ) ) ) {
			$err[] = sprintf( 'Zeile %d: %s', $n + 1, $line );
			continue;
		}
		$rows[] = array(
			'bike'    => $p[0],
			'key'     => wf_zub_norm( $p[0] ),
			'jahre'   => $y,
			'jtext'   => $p[1],
			'art'     => $p[2],
			'id'      => (int) $p[3],
			'auswahl' => ! empty( $p[4] ),
		);
	}
	return array( $rows, $err );
}

/* ---------------------------------------------------------------------
 * 2) Bike am Warenkorb-Artikel erkennen
 * ------------------------------------------------------------------ */

/** Formularangaben des Artikels: Marke, Modell, Baujahr, genaues Baujahr. */
function wf_zub_angaben( $item ) {
	$a    = array( 'marke' => '', 'modell' => '', 'jahr' => '', 'genau' => '' );
	$lead = isset( $item['_gravity_form_lead'] ) && is_array( $item['_gravity_form_lead'] ) ? $item['_gravity_form_lead'] : array();
	$v    = function ( $id ) use ( $lead ) {
		return isset( $lead[ $id ] ) && is_scalar( $lead[ $id ] ) ? trim( (string) $lead[ $id ] ) : '';
	};
	if ( '' !== $v( 58 ) ) {
		$a['marke'] = $v( 58 );
		// Modellfelder: 103–112 in Formular 71, 200–220 in Formular 73, 50 = freie Eingabe.
		// Formularnummer beachten: In anderen Formularen können diese Nummern etwas anderes sein.
		$form = (int) ( isset( $lead['form_id'] ) ? $lead['form_id'] : ( isset( $item['_gravity_form_data']['id'] ) ? $item['_gravity_form_data']['id'] : 0 ) );
		$ids  = 71 === $form ? range( 103, 112 ) : ( 73 === $form ? range( 200, 220 ) : array() );
		foreach ( $ids as $id ) {
			$m = $v( $id );
			if ( '' !== $m && 0 === mb_stripos( $m, $a['marke'] ) ) {
				$a['modell'] = $m;
				break;
			}
		}
		if ( '' === $a['modell'] ) {
			$a['modell'] = $v( 50 );
			$a['jahr']   = $v( 52 );
		} elseif ( 71 === $form ) {
			$a['jahr']  = $v( 113 );
			$a['genau'] = $v( 114 );
		}
		return $a;
	}
	// Reserve: dieselben Angaben, wie sie im Warenkorb beim Artikel stehen.
	$namen = array( 'marke' => 'marke', 'modell' => 'modell', 'baujahr' => 'jahr', 'genaues baujahr' => 'genau' );
	foreach ( (array) apply_filters( 'woocommerce_get_item_data', array(), $item ) as $d ) {
		$n = mb_strtolower( trim( wp_strip_all_tags( isset( $d['key'] ) ? $d['key'] : ( isset( $d['name'] ) ? $d['name'] : '' ) ), " :*\t\n" ) );
		$w = ! empty( $d['display'] ) ? $d['display'] : ( isset( $d['value'] ) ? $d['value'] : '' );
		if ( isset( $namen[ $n ] ) && is_scalar( $w ) ) {
			$a[ $namen[ $n ] ] = trim( html_entity_decode( wp_strip_all_tags( (string) $w ), ENT_QUOTES, 'UTF-8' ) );
		}
	}
	return $a;
}

/** Macht aus den Angaben das Bike: key, label, jahre (null = unbekannt). Null, wenn kein Modell erkennbar ist. */
function wf_zub_bike( $a ) {
	$marke  = $a['marke'];
	$modell = $a['modell'];
	if ( '' === $marke || '' === $modell || 'Andere' === $marke || preg_match( '/^(anderes modell|mein modell ist nicht dabei)$/iu', $modell ) ) {
		return null;
	}
	$jahre = wf_zub_jahre( $a['jahr'] );
	if ( preg_match( '/^alle baujahre$/iu', $a['jahr'] ) ) {
		$jahre = null; // „Alle Baujahre“ heißt im Formular nur: genaues Jahr steht im Zusatzfeld.
	}
	if ( preg_match( '/^(.*?)\s*\(([^()]*\d{4}[^()]*)\)$/u', $modell, $m ) ) { // Formular 73: „SMT (ab 2018)“.
		$modell = $m[1];
		$jahre  = wf_zub_jahre( $m[2] );
	}
	$genau = preg_match( '/^(19|20)\d{2}$/', $a['genau'] ) ? (int) $a['genau'] : 0;
	if ( $genau && ( ! $jahre || ( $genau >= $jahre[0] && $genau <= $jahre[1] ) ) ) {
		$jahre = array( $genau, $genau );
	}
	if ( 0 === mb_stripos( $modell, $marke ) ) {
		$modell = trim( mb_substr( $modell, mb_strlen( $marke ) ) );
	}
	$label = $marke . ' ' . $modell;

	// Gleiche Bikes mit anderer Schreibweise. Nur eindeutige Fälle, alles andere bleibt, wie es ist.
	$cc  = '(?:125|150|200|250|300|350|450|500)';
	$std = array(
		'KTM'       => array(
			"/^(?:$cc\s*)?EXC(?:[\s-]?F)?(?:\s*$cc)?$/i"     => 'KTM EXC',
			'/^EXC \/ EXC-F 125[–-]500$/iu'                  => 'KTM EXC',
			"/^(?:$cc\s*SX(?:[\s-]?F)?|SX(?:[\s-]?F)?\s*$cc)$/i" => 'KTM SX / SX-F',
			'/^690\s*SMC(?:[\s-]?R)?$/i'                     => 'KTM 690 SMC-R',
		),
		'Husqvarna' => array(
			'/^(?:FE|TE)\s*(?:125|150|250|300|350|450|501)$/i' => 'Husqvarna FE / TE',
			'/^701\s*(?:SM|Supermoto)$/i'                     => 'Husqvarna 701',
		),
		'Aprilia'   => array( '/^(?:SX|RX)\s*50$/i' => 'Aprilia SX/RX 50' ),
		'Derbi'     => array( '/^DRD Xtreme \/ Racing$/i' => 'Derbi Senda' ),
		'Beta'      => array( '/^RR\s*(?:250|300|350|390|400|430|450|480)$/i' => 'Beta RR 250-480' ),
		'Rieju'     => array( '/^MRT(?: \/ MRT)?(?: Pro)?(?:\s*(?:50|125|50-125))?$/i' => 'Rieju MRT' ),
	);
	$name = $label;
	foreach ( isset( $std[ $marke ] ) ? $std[ $marke ] : array() as $re => $ziel ) {
		if ( preg_match( $re, $modell ) ) {
			$name = $ziel;
			break;
		}
	}
	return array( 'key' => wf_zub_norm( $name ), 'label' => $label, 'jahre' => $jahre );
}

/* ---------------------------------------------------------------------
 * 3) Vorschläge bestimmen
 * ------------------------------------------------------------------ */

/** Passt die Zeile? Der ganze vom Kunden gewählte Zeitraum muss abgedeckt sein. */
function wf_zub_passt( $row, $bike ) {
	if ( 'allebikes' === $row['key'] ) {
		return true;
	}
	if ( ! $bike || $row['key'] !== $bike['key'] ) {
		return false;
	}
	$j = $bike['jahre'] ? $bike['jahre'] : array( 0, 9999 );
	return $row['jahre'][0] <= $j[0] && $row['jahre'][1] >= $j[1];
}

function wf_zub_lieferbar( $p ) {
	return $p instanceof WC_Product && 'publish' === $p->get_status() && '' === get_post_field( 'post_password', $p->get_id() )
		&& ! $p->is_type( array( 'external', 'grouped' ) ) && $p->is_in_stock() && $p->is_purchasable();
}

/** Vorschläge für ein Bike: höchstens eine Zeile je Art, höchstens WF_ZUB_MAX insgesamt. */
function wf_zub_vorschlaege( $bike, $im_korb, $rows ) {
	$arten = array();
	foreach ( $rows as $r ) {
		if ( wf_zub_passt( $r, $bike ) ) {
			$arten[ $r['art'] ][] = $r;
		}
	}
	$out = array();
	foreach ( $arten as $liste ) {
		if ( array_intersect( array_column( $liste, 'id' ), $im_korb ) ) {
			continue; // Liegt schon im Warenkorb, auch keine Alternative derselben Art anbieten.
		}
		foreach ( $liste as $r ) {
			$p = wc_get_product( $r['id'] );
			if ( wf_zub_lieferbar( $p ) ) {
				$out[] = array( 'produkt' => $p, 'auswahl' => $r['auswahl'] || ! $p->is_type( 'simple' ) );
				break;
			}
		}
	}
	return array_slice( $out, 0, WF_ZUB_MAX );
}

function wf_zub_ist_dekor( $product_id ) {
	static $cats = null;
	if ( null === $cats ) {
		$cats = WF_ZUB_DEKORE;
		foreach ( WF_ZUB_DEKORE as $c ) {
			$k    = get_term_children( $c, 'product_cat' );
			$cats = is_array( $k ) ? array_merge( $cats, $k ) : $cats;
		}
	}
	return has_term( $cats, 'product_cat', $product_id );
}

/* ---------------------------------------------------------------------
 * 4) Ausgabe im Warenkorb
 * ------------------------------------------------------------------ */
add_action(
	'woocommerce_after_cart_item_name',
	function ( $item ) {
		static $rows = null, $gezeigt = array();
		if ( ! is_cart() || ! wf_zub_aktiv() || empty( $item['product_id'] ) || ! wf_zub_ist_dekor( $item['product_id'] ) ) {
			return;
		}
		if ( null === $rows ) {
			list( $rows ) = wf_zub_parse( wf_zub_text() );
		}
		$bike = wf_zub_bike( wf_zub_angaben( $item ) );
		$korb = array_map( 'intval', array_column( WC()->cart->get_cart(), 'product_id' ) );
		$html = '';
		foreach ( wf_zub_vorschlaege( $bike, $korb, $rows ) as $v ) {
			$p = $v['produkt'];
			// Dasselbe Teil nicht zweimal zeigen: Auswahlartikel je Bike einmal, alles andere einmal im ganzen Warenkorb.
			$k = $p->get_id() . ( $v['auswahl'] && $bike ? '|' . $bike['label'] : '' );
			if ( isset( $gezeigt[ $k ] ) ) {
				continue;
			}
			$gezeigt[ $k ] = true;
			$url           = $p->get_permalink();
			$preis         = $p->get_price_html();
			if ( $v['auswahl'] && $p->is_type( 'simple' ) && ! preg_match( '/^\s*(ab|from)\b/iu', wp_strip_all_tags( $preis ) ) ) {
				$preis = 'ab ' . $preis; // Konfigurator-Artikel: Der Preis hängt von der Auswahl ab.
			}
			$html         .= '<li class="wf-zub-item"><a class="wf-zub-bild" href="' . esc_url( $url ) . '" tabindex="-1" aria-hidden="true">' . $p->get_image( 'woocommerce_thumbnail', array( 'class' => 'skip-lazy', 'data-no-lazy' => '1', 'loading' => 'eager', 'alt' => '' ) ) . '</a>'
				. '<div class="wf-zub-text"><a class="wf-zub-name" href="' . esc_url( $url ) . '">' . esc_html( $p->get_name() ) . '</a><span class="wf-zub-preis">' . wp_kses_post( $preis ) . '</span></div>'
				. ( $v['auswahl']
					? '<a class="wf-zub-btn" href="' . esc_url( $url ) . '" aria-label="' . esc_attr( $p->get_name() . ' auswählen' ) . '">Auswählen</a>'
					: '<button type="button" class="wf-zub-btn" data-wf-zub="' . esc_attr( $p->get_id() ) . '" data-url="' . esc_url( $url ) . '" aria-label="' . esc_attr( $p->get_name() . ' dazulegen' ) . '">Dazulegen</button>' )
				. '</li>';
		}
		if ( '' === $html ) {
			return;
		}
		echo '<div class="wf-zub" hidden><p class="wf-zub-titel">Passt zu deinem ' . esc_html( $bike ? $bike['label'] : 'Dekor' )
			. ( 'admin' === wf_zub_mode() ? ' <small>(nur für dich als Admin sichtbar)</small>' : '' )
			. '</p><ul>' . $html . '</ul><p class="wf-zub-msg" role="status"></p></div>'; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
	},
	20
);

/* Der Warenkorb wird von WooCommerce und WP Rocket nie zwischengespeichert. Zur Sicherheit noch einmal ausdrücklich. */
add_action(
	'template_redirect',
	function () {
		if ( is_cart() && wf_zub_aktiv() && ! defined( 'DONOTCACHEPAGE' ) ) {
			define( 'DONOTCACHEPAGE', true );
		}
	}
);

add_action(
	'wp_footer',
	function () {
		if ( ! is_cart() || ! wf_zub_aktiv() ) {
			return;
		}
		?>
<style id="wf-zub-css">
table.cart tr.wf-zub-row,table.cart tr.wf-zub-row>td{display:block!important;width:100%!important;max-width:none!important;border:0!important;background:none!important;padding:0!important;margin:0!important;clip-path:none!important;text-align:left!important;float:none!important}
table.cart tr.wf-zub-row>td:before,table.cart tr.wf-zub-row:before,table.cart tr.wf-zub-row:after{content:none!important;display:none!important}
.wf-zub{margin:8px 0 20px;padding:16px;background:#fff;border:2px solid #e4e8f0;color:#000}
.wf-zub .wf-zub-titel{margin:0 0 4px;font-size:18px;line-height:1.3;font-weight:700;color:#000}
.wf-zub .wf-zub-titel small{font-size:12px;font-weight:400;color:#666}
.wf-zub ul{list-style:none;margin:0;padding:0}
.wf-zub .wf-zub-item{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:12px;align-items:center;margin:0;padding:12px 0;border-top:1px solid #e4e8f0}
.wf-zub .wf-zub-item:first-child{border-top:0}
.wf-zub .wf-zub-item:last-child{padding-bottom:0}
.wf-zub .wf-zub-bild img{display:block;width:64px!important;max-width:none!important;height:56px!important;object-fit:cover;margin:0}
.wf-zub .wf-zub-name{display:block;font-size:15px;line-height:1.25;font-weight:600;color:#000;text-decoration:none;overflow-wrap:anywhere}
.wf-zub .wf-zub-preis{display:block;margin-top:2px;font-size:14px;line-height:1.3;color:#333;font-weight:400}
.wf-zub .wf-zub-preis small{font-size:12px;color:#666}
.wf-zub .wf-zub-btn{appearance:none;display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:116px;margin:0;padding:10px 18px;border:0;border-radius:0;background:#2475c9;color:#fff;font:inherit;font-size:14px;font-weight:600;line-height:1;text-decoration:none!important;cursor:pointer;clip-path:polygon(8px 0,100% 0,calc(100% - 8px) 100%,0 100%)}
.wf-zub .wf-zub-btn:hover{background:#000;color:#fff}
.wf-zub .wf-zub-btn:focus-visible{outline:0;background:#000;color:#fff;text-decoration:underline!important}
.wf-zub .wf-zub-btn[aria-busy=true]{opacity:.6;cursor:wait}
.wf-zub .wf-zub-msg{margin:8px 0 0;font-size:13px;color:#b32d2e}
.wf-zub .wf-zub-msg:empty{display:none}
@media(min-width:769px){.wf-zub{padding:20px}.wf-zub .wf-zub-item{grid-template-columns:80px minmax(0,1fr) auto;gap:16px}.wf-zub .wf-zub-bild img{width:80px!important;height:64px!important}}
</style>
<script id="wf-zub-js" data-no-defer="1" data-cfasync="false">
(function(){
	/* Kasten aus der Namensspalte in eine eigene Zeile unter dem Dekor setzen */
	function setzen(){
		document.querySelectorAll('.woocommerce-cart-form td .wf-zub[hidden]').forEach(function(box){
			var tr = box.closest('tr'); if (!tr) return;
			var z = document.createElement('tr'), td = document.createElement('td');
			z.className = 'wf-zub-row'; td.colSpan = tr.children.length; td.appendChild(box); z.appendChild(td);
			tr.parentNode.insertBefore(z, tr.nextSibling); box.hidden = false;
		});
	}
	function start(){
		setzen();
		var $ = window.jQuery; if (!$) return;
		$(document.body).on('updated_wc_div', setzen);
	}
	document.addEventListener('click', function(e){
		var b = e.target.closest && e.target.closest('button[data-wf-zub]'); if (!b) return;
		e.preventDefault(); if (b.getAttribute('aria-busy') === 'true') return;
		var $ = window.jQuery, msg = b.closest('.wf-zub').querySelector('.wf-zub-msg');
		if (!$ || !window.wc_cart_params) { location.href = b.dataset.url; return; }
		msg.textContent = ''; b.setAttribute('aria-busy', 'true'); b.textContent = 'Moment …';
		function fehler(){ b.removeAttribute('aria-busy'); b.textContent = 'Dazulegen'; msg.textContent = 'Das hat leider nicht geklappt. Bitte versuche es noch einmal.'; }
		$.post(wc_cart_params.wc_ajax_url.toString().replace('%%endpoint%%', 'add_to_cart'), {product_id: b.dataset.wfZub, quantity: 1}).done(function(r){
			if (!r) return fehler();
			if (r.error) { location.href = r.product_url || b.dataset.url; return; }
			/* Warenkorb und Summe über WooCommerce neu laden; der seitliche Warenkorb soll dabei nicht aufspringen */
			$(document.body).trigger('wc_update_cart').trigger('wc_fragment_refresh');
		}).fail(fehler);
	});
	if (document.readyState !== 'loading') start(); else document.addEventListener('DOMContentLoaded', start);
})();
</script>
		<?php
	},
	99
);

/* ---------------------------------------------------------------------
 * 5) Einstellungsseite: WooCommerce → Zubehör-Vorschläge
 * ------------------------------------------------------------------ */
add_action(
	'admin_menu',
	function () {
		add_submenu_page( 'woocommerce', 'Zubehör-Vorschläge', 'Zubehör-Vorschläge', 'manage_woocommerce', 'wf-zubehoer', 'wf_zub_seite' );
	},
	99
);

add_filter(
	'plugin_action_links_' . plugin_basename( __FILE__ ),
	function ( $l ) {
		array_unshift( $l, '<a href="' . esc_url( admin_url( 'admin.php?page=wf-zubehoer' ) ) . '">Einstellungen</a>' );
		return $l;
	}
);

function wf_zub_seite() {
	if ( ! current_user_can( 'manage_woocommerce' ) ) {
		return;
	}
	if ( isset( $_POST['wf_zub_mode'] ) && check_admin_referer( 'wf_zub' ) ) {
		$mode = sanitize_key( wp_unslash( $_POST['wf_zub_mode'] ) );
		$text = isset( $_POST['wf_zub_text'] ) ? sanitize_textarea_field( wp_unslash( $_POST['wf_zub_text'] ) ) : '';
		$std  = sanitize_textarea_field( (string) file_get_contents( __DIR__ . '/zuordnung.txt' ) );
		update_option(
			WF_ZUB_OPTION,
			array(
				'mode' => in_array( $mode, array( 'aus', 'admin', 'live' ), true ) ? $mode : 'admin',
				'text' => preg_replace( '/\R/u', "\n", $text ) === preg_replace( '/\R/u', "\n", $std ) ? '' : $text,
			),
			false
		);
		echo '<div class="notice notice-success"><p>Gespeichert.</p></div>';
	}
	list( $rows, $err ) = wf_zub_parse( wf_zub_text() );
	$mode               = wf_zub_mode();
	echo '<div class="wrap"><h1>Zubehör-Vorschläge im Warenkorb</h1>';
	if ( $err ) {
		echo '<div class="notice notice-error"><p><strong>Diese Zeilen sind nicht lesbar und werden übersprungen:</strong><br>' . implode( '<br>', array_map( 'esc_html', $err ) ) . '</p></div>';
	}
	echo '<form method="post">';
	wp_nonce_field( 'wf_zub' );
	echo '<h2>Sichtbarkeit</h2>';
	foreach ( array( 'aus' => 'Aus', 'admin' => 'Nur für mich als Admin', 'live' => 'Live für alle Kunden' ) as $k => $t ) {
		echo '<p><label><input type="radio" name="wf_zub_mode" value="' . esc_attr( $k ) . '"' . checked( $mode, $k, false ) . '> ' . esc_html( $t ) . '</label></p>';
	}
	echo '<h2>Zuordnung Bike zu Artikel</h2><p>Eine Zeile je Artikel: <code>Bike | Baujahr | Art | Produkt-ID | auswahl</code>. Zum Einschalten einer offenen Zeile das <code>#</code> davor löschen. Leer speichern stellt die Standardliste wieder her.</p>';
	echo '<textarea name="wf_zub_text" rows="28" class="large-text code" spellcheck="false">' . esc_textarea( wf_zub_text() ) . '</textarea>';
	submit_button( 'Speichern' );
	echo '</form><h2>Kontrolle</h2><table class="widefat striped"><thead><tr><th>Bike</th><th>Baujahr</th><th>Art</th><th>Artikel</th><th>Status</th></tr></thead><tbody>';
	foreach ( $rows as $r ) {
		$p = wc_get_product( $r['id'] );
		$s = ! $p ? '❌ Produkt-ID gibt es nicht' : ( wf_zub_lieferbar( $p ) ? '✅ wird vorgeschlagen' : '⏸ nicht auf Lager oder nicht veröffentlicht' );
		echo '<tr><td>' . esc_html( $r['bike'] ) . '</td><td>' . esc_html( $r['jtext'] ) . '</td><td>' . esc_html( $r['art'] ) . '</td><td>' . esc_html( $r['id'] . ( $p ? ' ' . $p->get_name() : '' ) ) . '</td><td>' . esc_html( $s ) . '</td></tr>';
	}
	echo '</tbody></table></div>';
}
