#include <X11/Xft/Xft.h>
#include <dlfcn.h>

static Display *display;
static XftFont *font;
static Visual *visual;
static Colormap colormap;

static int load_font(Display *connection)
{
    if (!font) {
        int screen = DefaultScreen(connection);
        display = connection;
        visual = DefaultVisual(connection, screen);
        colormap = DefaultColormap(connection, screen);
        font = XftFontOpenName(connection, screen, "Noto Sans Mono CJK JP:pixelsize=14");
    }
    return font != NULL;
}

void XmbDrawString(Display *connection, Drawable target, XFontSet fonts,
                   GC gc, int x, int y, const char *str, int length)
{
    XGCValues values;
    if (!load_font(connection) || !XGetGCValues(connection, gc, GCForeground, &values)) {
        void (*draw)(Display *, Drawable, XFontSet, GC, int, int, const char *, int) =
            dlsym(RTLD_NEXT, "XmbDrawString");
        draw(connection, target, fonts, gc, x, y, str, length);
        return;
    }
    XColor rgb = {.pixel = values.foreground};
    XQueryColor(connection, colormap, &rgb);
    XftColor color = {values.foreground, {rgb.red, rgb.green, rgb.blue, 65535}};
    XftDraw *draw = XftDrawCreate(connection, target, visual, colormap);
    XftDrawStringUtf8(draw, &color, font, x, y, (const FcChar8 *)str, length);
    XftDrawDestroy(draw);
}

int XmbTextEscapement(XFontSet fonts, const char *str, int length)
{
    if (!font) {
        int (*measure)(XFontSet, const char *, int) = dlsym(RTLD_NEXT, "XmbTextEscapement");
        return measure(fonts, str, length);
    }
    XGlyphInfo extents;
    XftTextExtentsUtf8(display, font, (const FcChar8 *)str, length, &extents);
    return extents.xOff;
}
