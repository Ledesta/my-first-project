<?php
/**
 * Plugin Name: Amharic Intelligence Academy
 * Description: Serves the Amharic course at /academy/ and gives the teacher a page for recording lesson audio. Unlisted and hidden from search engines until you make it public in Settings > Amharic Academy.
 * Version: 1.0.0
 * Requires at least: 6.0
 * Requires PHP: 7.4
 */

defined( 'ABSPATH' ) || exit;

const AIA_VERSION   = '1.0.0';
const AIA_MAX_BYTES = 5242880; // 5 MB a recording.
const AIA_CAN       = 'edit_others_posts'; // Editors and administrators may record.

function aia_line_id_ok( $id ) {
	return is_string( $id ) && 1 === preg_match( '/^(u\d{1,2}-[dw]\d{1,2}|f\d{1,2}-[wl]\d{1,2}|f-1[23][0-9a-f]{2})$/D', $id );
}

function aia_audio_dir() {
	$up = wp_upload_dir();
	return array( 'path' => $up['basedir'] . '/amharic-academy', 'url' => set_url_scheme( $up['baseurl'] . '/amharic-academy/' ) );
}

/* ---------- pages: /academy/ and /academy/studio/ ---------- */
add_action( 'init', function () {
	$path = wp_parse_url( isset( $_SERVER['REQUEST_URI'] ) ? wp_unslash( $_SERVER['REQUEST_URI'] ) : '', PHP_URL_PATH );
	$home = rtrim( (string) wp_parse_url( home_url(), PHP_URL_PATH ), '/' );
	$page = array( '/academy' => 'index', '/academy/studio' => 'studio' );
	$key  = is_string( $path ) ? rtrim( $path, '/' ) : '';
	$key  = '' !== $home && 0 === strpos( $key, $home . '/' ) ? substr( $key, strlen( $home ) ) : $key;
	if ( ! isset( $page[ $key ] ) ) {
		return;
	}
	if ( '/' !== substr( $path, -1 ) ) {
		wp_safe_redirect( home_url( $key . '/' ) );
		exit;
	}
	$studio = 'studio' === $page[ $key ];
	if ( $studio && ! is_user_logged_in() ) {
		wp_safe_redirect( wp_login_url( home_url( '/academy/studio/' ) ) );
		exit;
	}
	if ( $studio && ! current_user_can( AIA_CAN ) ) {
		wp_die( 'Only editors and administrators can record lessons.', 'Recording studio', array( 'response' => 403 ) );
	}

	$html = file_get_contents( __DIR__ . '/app/' . $page[ $key ] . '.html' );
	$base = plugins_url( 'app/', __FILE__ );
	$html = preg_replace( '#(href|src)="((?:css|js)/[^"]+)"#', '$1="' . esc_url( $base ) . '$2?v=' . AIA_VERSION . '"', $html );
	$html = str_replace( 'href="index.html"', 'href="' . esc_url( home_url( '/academy/' ) ) . '"', $html );

	$config = array( 'audioBase' => aia_audio_dir()['url'], 'audio' => (object) get_option( 'aia_audio', array() ) );
	if ( $studio ) {
		$config['save']  = rest_url( 'amharic-academy/v1/audio/' );
		$config['nonce'] = wp_create_nonce( 'wp_rest' );
	}
	$tag  = '<script>window.AIA=' . wp_json_encode( $config, JSON_HEX_TAG | JSON_HEX_AMP ) . '</script>';
	$at   = strpos( $html, '<script' );
	$html = substr( $html, 0, $at ) . $tag . "\n" . substr( $html, $at );

	nocache_headers();
	header( 'Content-Type: text/html; charset=utf-8' );
	if ( $studio || ! get_option( 'aia_public' ) ) {
		header( 'X-Robots-Tag: noindex, nofollow' );
	}
	echo $html; // phpcs:ignore -- the plugin's own page.
	exit;
}, 99 );

/* ---------- saving a recording ---------- */
add_action( 'rest_api_init', function () {
	register_rest_route( 'amharic-academy/v1', '/audio/(?P<id>[a-z0-9-]+)', array(
		'methods'             => 'POST',
		'permission_callback' => function () {
			return current_user_can( AIA_CAN );
		},
		'args'                => array( 'id' => array( 'validate_callback' => 'aia_line_id_ok' ) ),
		'callback'            => 'aia_save_audio',
	) );
} );

function aia_save_audio( WP_REST_Request $request ) {
	$id   = $request->get_url_params()['id'];
	$body = $request->get_body();
	if ( ! aia_line_id_ok( $id ) || strlen( $body ) < 100 || strlen( $body ) > AIA_MAX_BYTES ) {
		return new WP_Error( 'aia_bad', 'The recording is empty or too long.', array( 'status' => 400 ) );
	}
	// Decide the type from the bytes, never from what the browser says.
	if ( 'ftyp' === substr( $body, 4, 4 ) ) {
		$ext = 'm4a';
	} elseif ( "\x1A\x45\xDF\xA3" === substr( $body, 0, 4 ) ) {
		$ext = 'webm';
	} else {
		return new WP_Error( 'aia_type', 'This is not a recording the site can play.', array( 'status' => 415 ) );
	}
	$dir  = aia_audio_dir()['path'];
	$name = $id . '-' . time() . '-' . strtolower( wp_generate_password( 4, false ) ) . '.' . $ext;
	if ( ! wp_mkdir_p( $dir ) || strlen( $body ) !== file_put_contents( $dir . '/' . $name, $body ) ) {
		return new WP_Error( 'aia_disk', 'The site could not save the file.', array( 'status' => 500 ) );
	}
	$map = get_option( 'aia_audio', array() );
	$old = isset( $map[ $id ] ) ? $map[ $id ] : '';
	$map[ $id ] = $name;
	update_option( 'aia_audio', $map, false );
	if ( $old && basename( $old ) === $old && is_file( $dir . '/' . $old ) ) {
		wp_delete_file( $dir . '/' . $old );
	}
	return array( 'file' => $name );
}

/* ---------- settings ---------- */
add_action( 'admin_init', function () {
	register_setting( 'aia', 'aia_public', array( 'type' => 'boolean', 'default' => false, 'sanitize_callback' => 'rest_sanitize_boolean' ) );
} );
add_action( 'admin_menu', function () {
	add_options_page( 'Amharic Academy', 'Amharic Academy', 'manage_options', 'amharic-academy', function () {
		?>
		<div class="wrap">
			<h1>Amharic Academy</h1>
			<p><a class="button button-primary" href="<?php echo esc_url( home_url( '/academy/' ) ); ?>">Open the course</a>
			<a class="button" href="<?php echo esc_url( home_url( '/academy/studio/' ) ); ?>">Record lessons</a></p>
			<p>Lines recorded so far: <?php echo (int) count( get_option( 'aia_audio', array() ) ); ?></p>
			<form method="post" action="options.php">
				<?php settings_fields( 'aia' ); ?>
				<p><label><input type="checkbox" name="aia_public" value="1" <?php checked( get_option( 'aia_public' ) ); ?>> Let search engines list the course</label></p>
				<p class="description">Leave this off while you are testing. Anyone who has the link can still open the course.</p>
				<?php submit_button(); ?>
			</form>
		</div>
		<?php
	} );
} );
