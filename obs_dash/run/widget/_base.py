# For GTK4 Layer Shell to get linked before libwayland-client we must explicitly load it before importing with gi
# ref: https://github.com/wmww/gtk4-layer-shell/blob/main/examples/simple-example.py
from ctypes import CDLL

import cairo
import gi

from obs_dash.run.args import Args

from .client import OBS_Client
from .style import CSS

# pre-loading
CDLL('libgtk4-layer-shell.so')
# pre-checking
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
gi.require_version('Gtk4LayerShell', '1.0')

# MUST load after CDLL("libgtk4-layer-shell.so") pre-loading
# should load after gi.require_version pre-checking
from gi.repository import Gdk, GLib, Gtk  # type: ignore # noqa
from gi.repository import Gtk4LayerShell as LayerShell  # type: ignore # noqa


class OBS_Dash_Widget(Gtk.Application):
    def __init__(self, args: Args) -> None:
        super().__init__()
        # attrs
        self._show_video = args.show_video
        self._show_audio = args.show_audio
        # client
        self._client = OBS_Client(
            args,
            set_text=self.set_text,
            set_css_classes=self.set_css_classes,
            set_video_picture_image=self.set_video_picture_image,
            set_audio_levelbar_values=self.set_audio_levelbar_values,
        )
        # UI components
        self._box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self._timer_label = Gtk.Label(label='00:00:00')
        self._preview_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self._preview_box.add_css_class('preview-box')
        self._video_picture = Gtk.Picture()
        self._video_picture.set_size_request(args.video_width, args.video_height)
        self._audio_levelbars = (Gtk.LevelBar(), Gtk.LevelBar())
        for bar in self._audio_levelbars:
            bar.set_orientation(Gtk.Orientation.VERTICAL)
            bar.set_inverted(True)
            bar.set_min_value(0.0)
            bar.set_max_value(1.0)
            bar.add_offset_value('low', 0.667)
            bar.add_offset_value('high', 0.867)
            bar.add_offset_value('full', 1.0)

    def do_activate(self) -> None:
        # Create a window
        win = Gtk.ApplicationWindow(application=self)

        # Initialize Layer Shell
        LayerShell.init_for_window(win)

        # Set Layer (Top means above normal windows, Overlay means above everything)
        LayerShell.set_layer(win, LayerShell.Layer.OVERLAY)

        # Position the widget (Top Right corner)
        LayerShell.set_anchor(win, LayerShell.Edge.TOP, True)
        LayerShell.set_anchor(win, LayerShell.Edge.RIGHT, True)
        LayerShell.set_margin(win, LayerShell.Edge.TOP, 20)
        LayerShell.set_margin(win, LayerShell.Edge.RIGHT, 20)

        # Add Conditional Preview Widget
        if self._show_video or self._show_audio:
            self._preview_box.append(self._video_picture)
            self._preview_box.append(self._audio_levelbars[0])
            self._preview_box.append(self._audio_levelbars[1])
            self._box.append(self._preview_box)

        # Add Timer Label
        self._timer_label.set_halign(Gtk.Align.CENTER)
        self._timer_label.set_valign(Gtk.Align.CENTER)
        self._box.append(self._timer_label)

        # Styling UI components via CSS
        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(CSS, -1)
        Gtk.StyleContext.add_provider_for_display(
            win.get_display(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_USER,
        )

        # Add box to window
        win.set_child(self._box)
        win.present()

        # CRITICAL: Force mouse passthrough for the entire screen. This must happen after win.present()
        # Create an empty cairo region and assign
        # In GTK4 Python, Gdk.surface.set_input_region takes a cairo.Region
        if (native := win.get_native()) is not None and (surface := native.get_surface()) is not None:
            empty_region = cairo.Region()
            surface.set_input_region(empty_region)

        # launch the client
        self._client.run()

    def set_text(self, text: str) -> None:
        def callback(text: str) -> bool:
            self._timer_label.set_text(text)
            return False  # Required for idle_add one-shot calls
        GLib.idle_add(callback, text)

    def set_css_classes(self, *names: str) -> None:
        def callback(*names: str) -> bool:
            self._box.set_css_classes(*names)
            return False
        GLib.idle_add(callback, names)

    def set_video_picture_image(self, image: bytes | None) -> None:
        # return when preview is disabled
        if not self._show_video:
            return
        # return when ping failed
        if image is None:
            self._video_picture.set_paintable(None)
            return

        def callback(image: bytes | None) -> bool:
            # make new texture from the bytes
            gbytes = GLib.Bytes.new(image)
            texture = Gdk.Texture.new_from_bytes(gbytes)
            # paint the texture
            self._video_picture.set_paintable(texture)
            return False
        GLib.idle_add(callback, image)

    def set_audio_levelbar_values(self, left: float, right: float) -> None:
        # return when preview is disabled
        if not self._show_audio:
            return

        def callback(left: float, right: float) -> bool:
            # set the levelbar value
            self._audio_levelbars[0].set_value(left)
            self._audio_levelbars[1].set_value(right)
            return False
        GLib.idle_add(callback, left, right)
