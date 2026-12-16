import re, sys
from pathlib import Path

def rd(p): return Path(p).read_text(encoding="utf-8")
def wr(p, s):
    P = Path(p); P.parent.mkdir(parents=True, exist_ok=True)
    P.write_text(s, encoding="utf-8")
def rep(p, old, new):
    t = rd(p)
    if old not in t: sys.exit(f"НЕ ЗНАЙДЕНО в {p}: {old}")
    wr(p, t.replace(old, new, 1))
def rx(p, pat, new, flags=0):
    t = rd(p)
    t2, n = re.subn(pat, lambda m: new, t, count=1, flags=flags)
    if n == 0: sys.exit(f"НЕ ЗНАЙДЕНО в {p}: {pat}")
    wr(p, t2)

wr("build.gradle", """buildscript {
    repositories { google(); mavenCentral() }
    dependencies { classpath 'com.android.tools.build:gradle:7.4.2' }
}
allprojects {
    repositories { google(); mavenCentral() }
}
""")
wr("gradle.properties", """org.gradle.jvmargs=-Xmx1536m
android.useAndroidX=true
android.nonFinalResIds=false\nandroid.suppressUnsupportedCompileSdk=34
""")
wr("app/build.gradle", """apply plugin: 'com.android.application'
android {
    namespace 'org.pocketworkstation.pckeyboard'
    compileSdk 34
    ndkVersion '26.1.10909125'
    defaultConfig {
        applicationId 'org.pocketworkstation.pckeyboard.alpha'
        minSdkVersion 21
        targetSdkVersion 34
        versionCode 1040009
        versionName "1.40.7-glass3"
        ndk { abiFilters 'armeabi-v7a', 'arm64-v8a' }
        externalNativeBuild { cmake { cppFlags "" } }
    }
    signingConfigs {
        glass {
            storeFile file('glass-debug.jks')
            storePassword 'glassdebug'
            keyAlias 'glass'
            keyPassword 'glassdebug'
        }
    }
    buildTypes {
        release { minifyEnabled false; signingConfig signingConfigs.glass }
        debug { minifyEnabled false; signingConfig signingConfigs.glass }
    }
    externalNativeBuild { cmake { path "CMakeLists.txt" } }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
    lintOptions { checkReleaseBuilds false; abortOnError false }
}
dependencies {
    implementation fileTree(include: ['*.jar'], dir: 'libs')
    implementation 'androidx.core:core:1.13.1'
}
""")

M = "app/src/main/AndroidManifest.xml"
t = rd(M)
t = re.sub(r'\s+package="[^"]*"', '', t, count=1)
if 'android:exported' not in t:
    t = t.replace('<service ', '<service android:exported="true" ')
    t = t.replace('<activity ', '<activity android:exported="true" ')
t = t.replace('<uses-permission',
    '<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>\n    <uses-permission', 1)
wr(M, t)
# Per-app language switch (Android 13+): English default, Ukrainian optional
wr(M, rd(M).replace('<application ', '<application android:localeConfig="@xml/locales_config" ', 1))
wr("app/src/main/res/xml/locales_config.xml", """<?xml version="1.0" encoding="utf-8"?>
<locale-config xmlns:android="http://schemas.android.com/apk/res/android">
    <locale android:name="en" />
    <locale android:name="uk" />
</locale-config>
""")

P = "app/src/main/java/org/pocketworkstation/pckeyboard/"

# Кнопка «More» веде на цей форк, а не на Play Store апстріму
MAIN = P + "Main.java"
rep(MAIN, 'private final static String MARKET_URI = "market://search?q=pub:\\"Klaus Weidner\\"";',
    'private final static String MARKET_URI = "https://github.com/tarasveresuk1-hue/cdda-glass-keyboard";')
rep("app/src/main/res/values/strings.xml",
    '<string name="main_setup_get_dicts">More</string>',
    '<string name="main_setup_get_dicts">Project</string>')
rep("app/src/main/res/values/strings.xml",
    '<string name="no_market_warning">Unable to launch Play Store.</string>',
    '<string name="no_market_warning">Open the project on GitHub instead.</string>')
L = P + "LatinIME.java"
rep(L, "import android.support.v4.app.NotificationCompat;",
       "import androidx.core.app.NotificationCompat;\nimport androidx.core.content.ContextCompat;")
rep(L, "import android.support.v4.app.NotificationManagerCompat;",
       "import androidx.core.app.NotificationManagerCompat;")
rep(L, "registerReceiver(mNotificationReceiver, pFilter);",
       "ContextCompat.registerReceiver(this, mNotificationReceiver, pFilter, ContextCompat.RECEIVER_NOT_EXPORTED);")
t = rd(L)
t, n = re.subn(r'(PendingIntent\.getBroadcast\([^;]*?),\s*0\)',
                r'\1, PendingIntent.FLAG_IMMUTABLE)', t)
print("PendingIntent виправлено:", n)
wr(L, t)
rep(L, "super.onCreate();",
 "super.onCreate();\n        getWindow().getWindow().setBackgroundDrawable("
 "new android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT));")

NEW_INSETS = """public void onComputeInsets(InputMethodService.Insets outInsets) {
        super.onComputeInsets(outInsets);
        if (isFullscreenMode()) return;
        if (sKeyboardSettings.overlayMode) {
            android.view.View inputView = mKeyboardSwitcher.getInputView();
            android.view.View decor = getWindow().getWindow().getDecorView();
            if (inputView != null && inputView.isShown() && decor != null) {
                int[] kLoc = new int[2];
                int[] dLoc = new int[2];
                inputView.getLocationOnScreen(kLoc);
                decor.getLocationOnScreen(dLoc);
                int kbTop = kLoc[1] - dLoc[1];
                int decorH = decor.getHeight();
                outInsets.contentTopInsets = decorH;
                outInsets.visibleTopInsets = decorH;
                outInsets.touchableInsets = InputMethodService.Insets.TOUCHABLE_INSETS_REGION;
                outInsets.touchableRegion.set(0, kbTop, decor.getWidth(), decorH);
                return;
            }
        }
        outInsets.contentTopInsets = outInsets.visibleTopInsets;
    }"""
rx(L, r'public void onComputeInsets\([^)]*\)\s*\{.*?\n    \}', NEW_INSETS, re.S)

G = P + "GlobalKeyboardSettings.java"
rep(G, 'public String suggestedPunctuation = "!?,.";',
 'public String suggestedPunctuation = "!?,.";\n'
 '    public int keyboardOpacity = 100;\n    public boolean overlayMode = false;')
rep(G, "// Set initial values", """addStringPref("pref_keyboard_opacity", new StringPref() {
            public void set(String val) { keyboardOpacity = Math.round(Float.parseFloat(val)); }
            public String getDefault() { return "100"; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });
        addBooleanPref("pref_overlay_mode", new BooleanPref() {
            public void set(boolean val) { overlayMode = val; }
            public boolean getDefault() { return false; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });

        // Set initial values""")

S = "app/src/main/res/values/strings.xml"
rep(S, "</resources>", """    <string name="title_keyboard_opacity">Keyboard opacity</string>
    <string name="title_overlay_mode">Overlay on top of app</string>
    <string name="summary_overlay_on">App keeps its size; keyboard floats on top</string>
    <string name="summary_overlay_off">App shrinks to make room for the keyboard</string>
</resources>""")

X = "app/src/main/res/xml/prefs.xml"
t = rd(X)
i = t.find("settings_height_portrait")
if i < 0: sys.exit("НЕ ЗНАЙДЕНО в prefs.xml: settings_height_portrait")
j = t.find("/>", i) + 2
PREFS = """
    <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
            android:defaultValue="100"
            hk:minValue="20" hk:maxValue="100" hk:step="5"
            hk:displayFormat="%.0f%%"
            android:key="pref_keyboard_opacity"
            android:title="@string/title_keyboard_opacity"
            android:persistent="true" />
    <CheckBoxPreference
            android:key="pref_overlay_mode"
            android:title="@string/title_overlay_mode"
            android:summaryOn="@string/summary_overlay_on"
            android:summaryOff="@string/summary_overlay_off"
            android:defaultValue="false"
            android:persistent="true" />"""
wr(X, t[:j] + PREFS + t[j:])

V = P + "LatinKeyboardBaseView.java"
rx(V, r'mPadding = new Rect\(0,\s*0,\s*0,\s*0\);',
 """int a255 = LatinIME.sKeyboardSettings.keyboardOpacity * 255 / 100;
        mKeyBackground = mKeyBackground.mutate();
        mKeyBackground.setAlpha(a255);
        if (getBackground() != null) getBackground().mutate().setAlpha(a255);
        mPadding = new Rect(0, 0, 0, 0);""")
print("OK")

import glob
for f in glob.glob("app/src/main/res/values*/strings.xml"):
    s = rd(f)
    s2 = re.sub(r'(<string name="english_ime_name"[^>]*>)[^<]*(</string>)', lambda m: m.group(1) + "CDDA Glass Keyboard" + m.group(2), s)
    s2 = s2.replace("Hacker\\'s Keyboard", "CDDA Glass Keyboard").replace("Hacker's Keyboard", "CDDA Glass Keyboard")
    if s2 != s: wr(f, s2)
wr(M, rd(M).replace("Hacker's Keyboard", "CDDA Glass Keyboard"))

# ===== GLASS v2 =====
wr("app/src/main/res/values/glass.xml", """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="glass_screen_title">Glass: look and transparency</string>
    <string name="glass_screen_summary">Opacity, button outline and fill, overlay mode</string>
    <string name="glass_cat_general">General</string>
    <string name="glass_cat_transparency">Transparency</string>
    <string name="glass_cat_letters">Letters</string>
    <string name="glass_cat_keys">Key shapes</string>
    <string name="glass_cat_cdda">CDDA controls</string>
    <string name="glass_key_outline_color">Key outline color</string>
    <string name="glass_total_opacity">Overall opacity (everything)</string>
    <string name="glass_bg_opacity">Keyboard background opacity</string>
    <string name="glass_popup_opacity">Popup key preview opacity</string>
    <string name="glass_own_style">Own button style</string>
    <string name="glass_own_style_summary">Rounded buttons with adjustable fill and outline</string>
    <string name="glass_fill_opacity">Button fill opacity</string>
    <string name="glass_fill_color">Button fill color</string>
    <string name="glass_outline_width">Outline thickness</string>
    <string name="glass_outline_opacity">Outline opacity</string>
    <string name="glass_outline_color">Outline color</string>
    <string name="glass_corner_radius">Corner radius</string>
    <string-array name="glass_fill_names">
        <item>Black</item><item>Dark gray</item><item>Dark blue</item>
        <item>Dark green</item><item>Dark red</item><item>Gray</item>
    </string-array>
    <string-array name="glass_fill_values">
        <item>#000000</item><item>#333333</item><item>#1E3A5F</item>
        <item>#1F4D2B</item><item>#5A1E1E</item><item>#666666</item>
    </string-array>
    <string-array name="glass_outline_names">
        <item>White</item><item>Green</item><item>Cyan</item>
        <item>Yellow</item><item>Orange</item><item>Red</item>
    </string-array>
    <string-array name="glass_outline_values">
        <item>#FFFFFF</item><item>#00E676</item><item>#00E5FF</item>
        <item>#FFEB3B</item><item>#FF9800</item><item>#FF5252</item>
    </string-array>
</resources>
""")

# --- prefs.xml: прибрати старі пункти, додати окремий екран
t = rd(X)
t, n = re.subn(r'\n    <org\.pocketworkstation\.pckeyboard\.SeekBarPreferenceString\s+android:defaultValue="100"\s+hk:minValue="20".*?pref_overlay_mode.*?android:persistent="true" />', '', t, count=1, flags=re.S)
if n == 0: sys.exit("НЕ ЗНАЙДЕНО в prefs.xml: старі пункти прозорості")
SCREEN = """
    <PreferenceScreen
            android:key="glass_screen"
            android:title="@string/glass_screen_title"
            android:summary="@string/glass_screen_summary">
        <PreferenceCategory android:title="@string/glass_cat_transparency">
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="100" hk:minValue="5" hk:maxValue="100" hk:step="5"
                    hk:displayFormat="%.0f%%"
                    android:key="pref_keyboard_opacity"
                    android:title="@string/glass_total_opacity" android:persistent="true" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="100" hk:minValue="0" hk:maxValue="100" hk:step="5"
                    hk:displayFormat="%.0f%%"
                    android:key="pref_bg_opacity"
                    android:title="@string/glass_bg_opacity" android:persistent="true" />
            <CheckBoxPreference
                    android:key="pref_overlay_mode"
                    android:title="@string/title_overlay_mode"
                    android:summaryOn="@string/summary_overlay_on"
                    android:summaryOff="@string/summary_overlay_off"
                    android:defaultValue="false" android:persistent="true" />
        </PreferenceCategory>
        <PreferenceCategory android:title="@string/glass_cat_buttons">
            <CheckBoxPreference
                    android:key="pref_own_style"
                    android:title="@string/glass_own_style"
                    android:summary="@string/glass_own_style_summary"
                    android:defaultValue="true" android:persistent="true" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="100" hk:minValue="0" hk:maxValue="100" hk:step="5"
                    hk:displayFormat="%.0f%%"
                    android:key="pref_fill_opacity"
                    android:title="@string/glass_fill_opacity" android:persistent="true" />
            <ListPreference
                    android:key="pref_fill_color"
                    android:title="@string/glass_fill_color"
                    android:entries="@array/glass_fill_names"
                    android:entryValues="@array/glass_fill_values"
                    android:defaultValue="#333333" android:persistent="true" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="2" hk:minValue="0" hk:maxValue="12" hk:step="1"
                    hk:displayFormat="%.0f"
                    android:key="pref_outline_width"
                    android:title="@string/glass_outline_width" android:persistent="true" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="100" hk:minValue="0" hk:maxValue="100" hk:step="5"
                    hk:displayFormat="%.0f%%"
                    android:key="pref_outline_opacity"
                    android:title="@string/glass_outline_opacity" android:persistent="true" />
            <ListPreference
                    android:key="pref_outline_color"
                    android:title="@string/glass_outline_color"
                    android:entries="@array/glass_outline_names"
                    android:entryValues="@array/glass_outline_values"
                    android:defaultValue="#FFFFFF" android:persistent="true" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="6" hk:minValue="0" hk:maxValue="20" hk:step="1"
                    hk:displayFormat="%.0f"
                    android:key="pref_corner_radius"
                    android:title="@string/glass_corner_radius" android:persistent="true" />
        </PreferenceCategory>
    </PreferenceScreen>
"""
k = t.rfind("</PreferenceScreen>")
wr(X, t[:k] + SCREEN + t[k:])

# --- GlobalKeyboardSettings: поля й реєстрація
rep(G, "public boolean overlayMode = false;", """public boolean overlayMode = false;
    public int bgOpacity = 100, fillOpacity = 100, outlineOpacity = 100;
    public int outlineWidth = 2, cornerRadius = 6;
    public boolean ownStyle = true;
    public boolean solidKeys = false;
    public int fillColor = 0xFF333333, outlineColor = 0xFFFFFFFF;""")

def _ip(key, field, default):
    return """addStringPref("%s", new StringPref() {
            public void set(String val) { %s = Math.round(Float.parseFloat(val)); }
            public String getDefault() { return "%s"; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });
        """ % (key, field, default)

def _cp(key, field, default):
    return """addStringPref("%s", new StringPref() {
            public void set(String val) { try { %s = android.graphics.Color.parseColor(val); } catch (Exception e) { } }
            public String getDefault() { return "%s"; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });
        """ % (key, field, default)

NEWP = (_ip("pref_bg_opacity", "bgOpacity", "100")
      + _ip("pref_fill_opacity", "fillOpacity", "100")
      + _ip("pref_outline_opacity", "outlineOpacity", "100")
      + _ip("pref_outline_width", "outlineWidth", "2")
      + _ip("pref_corner_radius", "cornerRadius", "6")
      + _cp("pref_fill_color", "fillColor", "#333333")
      + _cp("pref_outline_color", "outlineColor", "#FFFFFF")
      + """addBooleanPref("pref_own_style", new BooleanPref() {
            public void set(boolean val) { ownStyle = val; }
            public boolean getDefault() { return true; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });
        addBooleanPref("pref_solid_keys", new BooleanPref() {
            public void set(boolean val) { solidKeys = val; }
            public boolean getDefault() { return false; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });

        """)
rep(G, "// Set initial values", NEWP + "// Set initial values")

# --- LatinKeyboardBaseView: метод малювання власної кнопки
GLASS_JAVA = """
    private final android.graphics.Paint mGlassFill = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.Paint mGlassStroke = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);

    private void drawGlassKey(android.graphics.Canvas c, int w, int h, int[] st) {
        GlobalKeyboardSettings gs = LatinIME.sKeyboardSettings;
        float dens = getResources().getDisplayMetrics().density;
        boolean hi = false;
        for (int s : st) {
            if (s == android.R.attr.state_pressed || s == android.R.attr.state_checked) hi = true;
        }
        float master = gs.keyboardOpacity / 100f;
        int base = gs.solidKeys ? 0xFFFFFFFF : gs.fillColor;
        int cr = android.graphics.Color.red(base);
        int cg = android.graphics.Color.green(base);
        int cb = android.graphics.Color.blue(base);
        if (hi) {
            cr += (255 - cr) * 35 / 100;
            cg += (255 - cg) * 35 / 100;
            cb += (255 - cb) * 35 / 100;
        }
        int fa = gs.solidKeys ? 255 : Math.round(255 * master * gs.fillOpacity / 100f);
        mGlassFill.setStyle(android.graphics.Paint.Style.FILL);
        mGlassFill.setColor(android.graphics.Color.argb(fa, cr, cg, cb));
        float sw = gs.outlineWidth * dens;
        float inset = sw / 2f + dens;
        android.graphics.RectF rect = new android.graphics.RectF(inset, inset, w - inset, h - inset);
        float rad = gs.cornerRadius * dens;
        c.drawRoundRect(rect, rad, rad, mGlassFill);
        if (sw > 0) {
            int oc = gs.outlineColor;
            int oa = Math.round(255 * master * gs.outlineOpacity / 100f);
            mGlassStroke.setStyle(android.graphics.Paint.Style.STROKE);
            mGlassStroke.setStrokeWidth(sw);
            mGlassStroke.setColor(android.graphics.Color.argb(oa,
                    android.graphics.Color.red(oc), android.graphics.Color.green(oc), android.graphics.Color.blue(oc)));
            c.drawRoundRect(rect, rad, rad, mGlassStroke);
        }
    }
"""
t = rd(V)
mm = re.search(r'public class LatinKeyboardBaseView\b[^{]*\{', t)
if not mm: sys.exit("НЕ ЗНАЙДЕНО в LatinKeyboardBaseView: оголошення класу")
wr(V, t[:mm.end()] + GLASS_JAVA + t[mm.end():])

rx(V, r'if \(mBackgroundAlpha != 255\) \{\s*keyBackground\.setAlpha\(mBackgroundAlpha\);\s*\}\s*keyBackground\.draw\(canvas\);',
 """if (LatinIME.sKeyboardSettings.ownStyle || LatinIME.sKeyboardSettings.solidKeys) {
                drawGlassKey(canvas, keyBackground.getBounds().right, keyBackground.getBounds().bottom, drawableState);
            } else {
                if (mBackgroundAlpha != 255) {
                    keyBackground.setAlpha(mBackgroundAlpha);
                }
                keyBackground.draw(canvas);
            }""")
rep(V, "if (getBackground() != null) getBackground().mutate().setAlpha(a255);",
       "if (getBackground() != null) getBackground().mutate().setAlpha(Math.round(a255 * LatinIME.sKeyboardSettings.bgOpacity / 100f));")

# --- перенести екран Glass на початок prefs.xml
t = rd(X)
s = t.find('    <PreferenceScreen\n            android:key="glass_screen"')
if s < 0: sys.exit("НЕ ЗНАЙДЕНО в prefs.xml: glass_screen")
e = t.find("    </PreferenceScreen>\n", s) + len("    </PreferenceScreen>\n")
blk = t[s:e]
t = t[:s] + t[e:]
m = t.find("\n    <PreferenceCategory")
if m < 0: sys.exit("НЕ ЗНАЙДЕНО в prefs.xml: перша PreferenceCategory")
wr(X, t[:m] + "\n" + blk + t[m:])
# --- перемикач мови застосунку (English за замовчуванням)
t = rd(X)
lang = '''    <ListPreference android:key="app_language"
        android:title="@string/glass_language"
        android:entries="@array/glass_language_names"
        android:entryValues="@array/glass_language_values"
        android:defaultValue="en"
        android:persistent="true" />
'''
anchor = '    <PreferenceScreen\n            android:key="glass_screen"'
if anchor not in t: sys.exit("НЕ ЗНАЙДЕНО в prefs.xml: glass_screen для мови")
wr(X, t.replace(anchor, lang + anchor, 1))

# --- прозорість бабла прев'ю
L = "app/src/main/java/org/pocketworkstation/pckeyboard/LatinKeyboardBaseView.java"
rep(G, "public int bgOpacity = 100,", "public int popupOpacity = 100;\n    public int bgOpacity = 100,")
rep(G, "// Set initial values", _ip("pref_popup_opacity", "popupOpacity", "100") + "// Set initial values")
rep(L, "popupPreviewX += mOffsetInWindow[0];", """{
            android.graphics.drawable.Drawable pbg = mPreviewText.getBackground();
            if (pbg != null) {
                pbg = pbg.mutate();
                pbg.setAlpha(Math.round(255f * LatinIME.sKeyboardSettings.keyboardOpacity / 100f * LatinIME.sKeyboardSettings.popupOpacity / 100f));
            }
        }
        popupPreviewX += mOffsetInWindow[0];""")
t = rd(X)
A = 'android:key="pref_bg_opacity"\n                    android:title="@string/glass_bg_opacity" android:persistent="true" />'
k = t.find(A)
if k < 0: sys.exit("НЕ ЗНАЙДЕНО в prefs.xml: pref_bg_opacity")
k += len(A)
t = t[:k] + """
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="100" hk:minValue="0" hk:maxValue="100" hk:step="5"
                    hk:displayFormat="%.0f%%"
                    android:key="pref_popup_opacity"
                    android:title="@string/glass_popup_opacity" android:persistent="true" />""" + t[k:]
wr(X, t)

# --- прозорість меню довгого натискання
rep(L, "mMiniKeyboardContainer = container;", """if (container.getBackground() != null) {
            container.setBackgroundDrawable(container.getBackground().mutate());
            container.getBackground().setAlpha(Math.round(255f * LatinIME.sKeyboardSettings.keyboardOpacity / 100f * LatinIME.sKeyboardSettings.popupOpacity / 100f));
        }
        mMiniKeyboardContainer = container;""")

# --- Користувацькі додатки Glass/CDDA: літери, кольори, UA, 8 напрямків ---
# Рядки та масиви для нових префів
GLASS_ARRAYS = """
    <string-array name="glass_label_values">
        <item>default</item><item>#FFFFFF</item><item>#00FF66</item><item>#FFC107</item><item>#42A5F5</item><item>#00BCD4</item>
    </string-array>
    <string-array name="glass_preset_values">
        <item>default</item><item>green</item><item>amber</item><item>blue</item><item>white</item>
    </string-array>"""
# Повний український переклад замість неповного upstream values-uk/strings.xml
wr("app/src/main/res/values-uk/strings.xml", rd("uk-strings.xml"))
wr("app/src/main/res/values-uk/glass.xml", rd("uk-glass.xml"))

GLASS_STRINGS = {
    "values/strings.xml": """
    <string name="glass_language">Language</string>
    <string-array name="glass_language_names">
        <item>English</item><item>Українська</item>
    </string-array>
    <string-array name="glass_language_values">
        <item>en</item><item>uk</item>
    </string-array>
    <string name="glass_label_opacity">Key label opacity</string>
    <string name="glass_label_opacity_summary">0% hides the letters, 100% makes them fully visible</string>
    <string name="glass_label_color">Key label color</string>
    <string name="glass_label_color_summary">Theme follows the keyboard theme; pick a fixed color for contrast</string>
    <string name="glass_label_outline_width">Letter outline width (px)</string>
    <string name="glass_label_outline_width_summary">0 turns the outline off</string>
    <string name="glass_label_outline_color">Letter outline color</string>
    <string name="glass_label_outline_opacity">Letter outline opacity</string>
    <string name="glass_color_preset">Color preset</string>
    <string name="glass_color_preset_summary">Ready-made combinations of label and outline colors</string>
    <string name="glass_cdda_mode">CDDA: joystick (8 directions)</string>
    <string name="glass_cdda_mode_summary">Drag in one of 8 directions to move, tap to wait</string>
    <string name="glass_cdda_threshold">Gesture threshold (px)</string>
    <string name="glass_cdda_threshold_summary">How far you must drag before a direction is detected</string>
    <string name="glass_cdda_help">How the CDDA joystick works</string>
    <string name="glass_cdda_help_short">Open the gesture guide</string>
    <string name="glass_cdda_help_text">Turn on the CDDA key, then drag anywhere on the keyboard in the direction you want to move:\n\n  Y     K     U\n   ↖    ↑    ↗\n  ←   tap   →\n   ↙    ↓    ↘\n  B     J     N\n\nTap without dragging = wait (.) in CDDA. Hold a direction to repeat the step continuously.</string>
    <string name="glass_cdda_repeat">Repeat while holding</string>
    <string name="glass_cdda_repeat_summary">Keep sending the direction while the finger stays down</string>
    <string name="glass_cdda_repeat_ms">Repeat interval (ms)</string>
    <string name="glass_cdda_preset">Apply CDDA preset</string>
    <string name="glass_cdda_preset_summary">Labels 0%, all glass 5%, popups 20%</string>
    <string name="glass_cdda_preset_done">CDDA preset applied</string>
    <string name="glass_solid_keys">Solid white keys (opaque)</string>
    <string name="glass_solid_keys_sum">Every key, including Enter, gets a solid white background that stays opaque</string>
    <string-array name="glass_outline_label_names">
        <item>White</item><item>Black</item><item>Green</item><item>Blue</item><item>Red</item><item>Yellow</item>
    </string-array>
    <string-array name="glass_outline_label_values">
        <item>#FFFFFF</item><item>#000000</item><item>#00E676</item><item>#00E5FF</item><item>#FF5252</item><item>#FFEB3B</item>
    </string-array>
    <string-array name="glass_label_names">
        <item>Theme</item><item>White</item><item>Green</item><item>Amber</item><item>Blue</item><item>Cyan</item>
    </string-array>
    <string-array name="glass_preset_names">
        <item>Default</item><item>Green monochrome</item><item>Amber</item><item>Blue</item><item>White</item>
    </string-array>""",
    "values-uk/strings.xml": """
    <string name="glass_language">Мова</string>
    <string-array name="glass_language_names">
        <item>English</item><item>Українська</item>
    </string-array>
    <string-array name="glass_language_values">
        <item>en</item><item>uk</item>
    </string-array>
    <string name="glass_label_opacity">Прозорість літер</string>
    <string name="glass_label_opacity_summary">0% приховує літери, 100% — повна видимість</string>
    <string name="glass_label_color">Колір літер</string>
    <string name="glass_label_color_summary">«Як у темі» бере колір теми; інший колір дає контраст</string>
    <string name="glass_label_outline_width">Товщина контуру літер (px)</string>
    <string name="glass_label_outline_width_summary">0 вимикає контур</string>
    <string name="glass_label_outline_color">Колір контуру літер</string>
    <string name="glass_label_outline_opacity">Прозорість контуру літер</string>
    <string name="glass_color_preset">Кольорова схема</string>
    <string name="glass_color_preset_summary">Готові поєднання кольорів літер і контуру</string>
    <string name="glass_cdda_mode">CDDA: джойстик (8 напрямків)</string>
    <string name="glass_cdda_mode_summary">Потягніть у потрібний бік — рух; дотик без тяги — очікування</string>
    <string name="glass_cdda_threshold">Поріг жесту (px)</string>
    <string name="glass_cdda_threshold_summary">Мінімальна відстань тяги, після якої напрямок розпізнається</string>
    <string name="glass_cdda_help">Як працює джойстик CDDA</string>
    <string name="glass_cdda_help_short">Відкрити підказку</string>
    <string name="glass_cdda_help_text">Увімкніть клавішу CDDA, потім тягніть будь-де по клавіатурі у потрібний бік:\n\n  Y     K     U\n   ↖    ↑    ↗\n  ←   дотик  →\n   ↙    ↓    ↘\n  B     J     N\n\nДотик без тяги = очікування (.) у CDDA. Тримайте палець у напрямку, щоб повторювати рух безперервно.</string>
    <string name="glass_cdda_repeat">Повторювати при утриманні</string>
    <string name="glass_cdda_repeat_summary">Постійно надсилати напрямок, поки палець на екрані</string>
    <string name="glass_cdda_repeat_ms">Інтервал повтору (мс)</string>
    <string name="glass_cdda_preset">Застосувати пресет CDDA</string>
    <string name="glass_cdda_preset_summary">Літери 0%, скло 5%, спливаючі 20%</string>
    <string name="glass_cdda_preset_done">Пресет CDDA застосовано</string>
    <string name="glass_solid_keys">Білі непрозорі клавіші</string>
    <string name="glass_solid_keys_sum">Усі клавіші, включно з Enter, мають суцільне біле тло, яке не стає прозорим</string>
    <string-array name="glass_outline_label_names">
        <item>Білий</item><item>Чорний</item><item>Зелений</item><item>Блакитний</item><item>Червоний</item><item>Жовтий</item>
    </string-array>
    <string-array name="glass_outline_label_values">
        <item>#FFFFFF</item><item>#000000</item><item>#00E676</item><item>#00E5FF</item><item>#FF5252</item><item>#FFEB3B</item>
    </string-array>
    <string-array name="glass_label_names">
        <item>Як у темі</item><item>Білий</item><item>Зелений</item><item>Бурштин</item><item>Синій</item><item>Ціан</item>
    </string-array>
    <string-array name="glass_preset_names">
        <item>За замовчуванням</item><item>Зелений монохром</item><item>Бурштин</item><item>Синій</item><item>Білий</item>
    </string-array>""",
}
for loc, add in GLASS_STRINGS.items():
    p = "app/src/main/res/" + loc
    t = rd(p)
    i = t.rfind("</resources>")
    wr(p, t[:i] + add + (GLASS_ARRAYS if loc == "values/strings.xml" else "") + "\n" + t[i:])

# Поля налаштувань
rep(G, "public int fillColor = 0xFF333333, outlineColor = 0xFFFFFFFF;",
    """public int fillColor = 0xFF333333, outlineColor = 0xFFFFFFFF;
    public int labelColor = 0, hintColor = 0;
    public int labelOutlineColor = 0xFFFFFFFF, labelOutlineOpacity = 100, labelOutlineWidth = 2;
    public int labelOpacity = 100, cddaThreshold = 48, cddaRepeatMs = 300;
    public boolean cddaMode = false, cddaRepeat = true;""")

NEWP = (_ip("pref_label_opacity", "labelOpacity", "100")
      + _ip("pref_label_outline_width", "labelOutlineWidth", "2")
      + _ip("pref_label_outline_opacity", "labelOutlineOpacity", "100")
      + """addStringPref("pref_label_outline_color", new StringPref() {
            public void set(String val) { try { labelOutlineColor = android.graphics.Color.parseColor(val); } catch (Exception e) { } }
            public String getDefault() { return "#FFFFFF"; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });
        """
      + """addStringPref("pref_label_color", new StringPref() {
            public void set(String val) {
                try {
                    labelColor = (val == null || val.equals("default")) ? 0 : android.graphics.Color.parseColor(val);
                } catch (Exception e) { labelColor = 0; }
            }
            public String getDefault() { return "#FFFFFF"; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });
        """
      + """addStringPref("pref_color_preset", new StringPref() {
            public void set(String val) {
                if ("green".equals(val)) {
                    fillColor = 0xFF0A2A12; outlineColor = 0xFF00FF66;
                    labelColor = 0xFF00FF66; hintColor = 0xFF008844;
                } else if ("amber".equals(val)) {
                    fillColor = 0xFF241A00; outlineColor = 0xFFFFC107;
                    labelColor = 0xFFFFC107; hintColor = 0xFF8D6E00;
                } else if ("blue".equals(val)) {
                    fillColor = 0xFF001424; outlineColor = 0xFF42A5F5;
                    labelColor = 0xFFE3F2FD; hintColor = 0xFF64B5F6;
                } else if ("white".equals(val)) {
                    fillColor = 0xFF222222; outlineColor = 0xFFFFFFFF;
                    labelColor = 0xFFFFFFFF; hintColor = 0xFFBBBBBB;
                }
            }
            public String getDefault() { return "default"; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });
        """
      + """addBooleanPref("pref_cdda_mode", new BooleanPref() {
            public void set(boolean val) { cddaMode = val; }
            public boolean getDefault() { return false; }
            public int getFlags() { return FLAG_PREF_RECREATE_INPUT_VIEW; }
        });
        """
      + _ip("pref_cdda_threshold", "cddaThreshold", "48")
      + _ip("pref_cdda_repeat_ms", "cddaRepeatMs", "300")
      + """addBooleanPref("pref_cdda_repeat", new BooleanPref() {
            public boolean getDefault() { return true; }
            public boolean get() { return cddaRepeat; }
            public void set(boolean val) { cddaRepeat = val; }
            public int getFlags() { return 0; }
        });
""")
rep(G, "// Set initial values", NEWP + "// Set initial values")

# Екран налаштувань
NEW_PREFS = """
            <CheckBoxPreference
                    android:key="pref_solid_keys"
                    android:title="@string/glass_solid_keys"
                    android:summary="@string/glass_solid_keys_sum"
                    android:defaultValue="false" android:persistent="true" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="100" hk:minValue="0" hk:maxValue="100" hk:step="5"
                    hk:displayFormat="%.0f%%"
                    android:key="pref_label_opacity"
                    android:title="@string/glass_label_opacity"
                    android:summary="@string/glass_label_opacity_summary" android:persistent="true" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="2" hk:minValue="0" hk:maxValue="8" hk:step="1"
                    hk:displayFormat="%.0f px"
                    android:key="pref_label_outline_width"
                    android:title="@string/glass_label_outline_width"
                    android:summary="@string/glass_label_outline_width_summary" android:persistent="true" />
            <ListPreference
                    android:entries="@array/glass_outline_label_names"
                    android:entryValues="@array/glass_outline_label_values"
                    android:key="pref_label_outline_color"
                    android:defaultValue="#FFFFFF" android:persistent="true"
                    android:title="@string/glass_label_outline_color" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="100" hk:minValue="0" hk:maxValue="100" hk:step="5"
                    hk:displayFormat="%.0f%%"
                    android:key="pref_label_outline_opacity"
                    android:title="@string/glass_label_outline_opacity" android:persistent="true" />
            <ListPreference
                    android:entries="@array/glass_label_names"
                    android:entryValues="@array/glass_label_values"
                    android:key="pref_label_color"
                    android:defaultValue="#FFFFFF" android:persistent="true"
                    android:title="@string/glass_label_color"
                    android:summary="@string/glass_label_color_summary" />
            <ListPreference
                    android:entries="@array/glass_preset_names"
                    android:entryValues="@array/glass_preset_values"
                    android:key="pref_color_preset"
                    android:defaultValue="default" android:persistent="true"
                    android:title="@string/glass_color_preset"
                    android:summary="@string/glass_color_preset_summary" />
            <CheckBoxPreference
                    android:key="pref_cdda_mode"
                    android:defaultValue="false" android:persistent="true"
                    android:title="@string/glass_cdda_mode"
                    android:summary="@string/glass_cdda_mode_summary" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="48" hk:minValue="16" hk:maxValue="160" hk:step="8"
                    hk:displayFormat="%.0f px"
                    android:key="pref_cdda_threshold"
                    android:title="@string/glass_cdda_threshold"
                    android:summary="@string/glass_cdda_threshold_summary" android:persistent="true" />
            <CheckBoxPreference
                    android:key="pref_cdda_repeat"
                    android:defaultValue="true" android:persistent="true"
                    android:title="@string/glass_cdda_repeat"
                    android:summary="@string/glass_cdda_repeat_summary" />
            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString
                    android:defaultValue="300" hk:minValue="50" hk:maxValue="1000" hk:step="50"
                    hk:displayFormat="%.0f ms"
                    android:key="pref_cdda_repeat_ms"
                    android:title="@string/glass_cdda_repeat_ms"
                    android:dependency="pref_cdda_repeat" android:persistent="true" />
            <Preference
                    android:key="pref_cdda_help"
                    android:title="@string/glass_cdda_help"
                    android:summary="@string/glass_cdda_help_short" />
            <Preference
                    android:key="pref_cdda_preset"
                    android:title="@string/glass_cdda_preset"
                    android:summary="@string/glass_cdda_preset_summary" />
"""
k = rd(X).find('android:key="pref_popup_opacity"')
if k < 0: sys.exit("НЕ ЗНАЙДЕНО в prefs.xml: pref_popup_opacity")
tt = rd(X)
j = tt.rfind('            <org.pocketworkstation.pckeyboard.SeekBarPreferenceString', 0, k)
if j < 0: sys.exit("НЕ ЗНАЙДЕНО в prefs.xml: початок pref_popup_opacity")
wr(X, tt[:j] + NEW_PREFS + tt[j:])

# Малювання: окрема прозорість і колір літер
rep(V, '        final Paint paintHint = mPaintHint;',
"""        final Paint paintHint = mPaintHint;
        final GlobalKeyboardSettings glass = LatinIME.sKeyboardSettings;
        int labelA = Math.round(255f * glass.labelOpacity / 100f);""")
rep(V, '            paint.setColor(key.isCursor ? mKeyCursorColor : mKeyTextColor);',
"""            paint.setColor(key.isCursor ? mKeyCursorColor : mKeyTextColor);
            if (glass.solidKeys) paint.setColor(0xFF222222);
            else if (glass.labelColor != 0) paint.setColor(glass.labelColor);
            paint.setAlpha(labelA);""")
rep(V, '        paintHint.setColor(mKeyHintColor);',
"""        paintHint.setColor(mKeyHintColor);
        if (glass.solidKeys) paintHint.setColor(0xFF555555);
        else if (glass.hintColor != 0) paintHint.setColor(glass.hintColor);
        paint.setAlpha(labelA);
        paintHint.setAlpha(labelA);""")
rep(V, '                paint.setShadowLayer(mShadowRadius, 0, 0, mShadowColor);',
'                paint.setShadowLayer(mShadowRadius, 0, 0, (mShadowColor & 0x00FFFFFF) | (labelA << 24));')
rep(V, '                    canvas.drawText(label, centerX, baseline, paint);',
"""                    if (glass.labelOutlineWidth > 0 && glass.labelOutlineOpacity > 0) {
                        paint.setStyle(android.graphics.Paint.Style.STROKE);
                        paint.setStrokeWidth(glass.labelOutlineWidth);
                        paint.setColor(glass.labelOutlineColor);
                        paint.setAlpha(Math.round(255f * glass.labelOutlineOpacity / 100f));
                        canvas.drawText(label, centerX, baseline, paint);
                        paint.setStyle(android.graphics.Paint.Style.FILL);
                        paint.setColor(key.isCursor ? mKeyCursorColor : mKeyTextColor);
                        if (glass.solidKeys) paint.setColor(0xFF222222);
            else if (glass.labelColor != 0) paint.setColor(glass.labelColor);
                        paint.setAlpha(labelA);
                    }
                    canvas.drawText(label, centerX, baseline, paint);""")

# Жест CDDA: джойстик (8 напрямків) будь-де на клавіатурі
rep(V, '    private final android.graphics.Paint mGlassStroke = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);',
"""    private final android.graphics.Paint mGlassStroke = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private float mCddaDownX, mCddaDownY;
    private int mCddaRepeatCode;
    private final android.os.Handler mCddaHandler = new android.os.Handler();
    private final Runnable mCddaRepeatTask = new Runnable() {
        public void run() {
            if (mCddaRepeatCode == 0 || !LatinIME.sKeyboardSettings.cddaRepeat) return;
            mKeyboardActionListener.onKey(mCddaRepeatCode, null, -1, -1);
            mCddaHandler.postDelayed(this,
                    Math.max(50, LatinIME.sKeyboardSettings.cddaRepeatMs));
        }
    };
    private void cddaStopRepeat() {
        mCddaHandler.removeCallbacks(mCddaRepeatTask);
        mCddaRepeatCode = 0;
    }
    private int cddaDirectionCode(float dx, float dy) {
        int th = LatinIME.sKeyboardSettings.cddaThreshold;
        if (Math.abs(dx) < th && Math.abs(dy) < th) return 0;
        if (Math.abs(dx) > Math.abs(dy) * 2) return dx < 0 ? -303 : -304;
        if (Math.abs(dy) > Math.abs(dx) * 2) return dy < 0 ? -301 : -306;
        return dx < 0 ? (dy < 0 ? -300 : -305) : (dy < 0 ? -302 : -307);
    }""")
rep(V, '    public boolean onTouchEvent(MotionEvent me) {\n        return onTouchEvent(me, false);\n    }',
"""    public boolean onTouchEvent(MotionEvent me) {
        if (LatinIME.sKeyboardSettings.cddaMode && me.getPointerCount() == 1) {
            boolean onToggle = false;
            if (mKeys != null) {
                int px = (int) me.getX() - getPaddingLeft();
                int py = (int) me.getY() - getPaddingTop();
                for (Key k : mKeys) {
                    if (k != null && k.codes != null && k.codes.length > 0
                            && (k.codes[0] == -210 || k.codes[0] == -211)
                            && px >= k.x && px <= k.x + k.width
                            && py >= k.y && py <= k.y + k.height) {
                        onToggle = true;
                        break;
                    }
                }
            }
            if (!onToggle) {
                int act = me.getActionMasked();
                if (act == MotionEvent.ACTION_DOWN) {
                    cddaStopRepeat();
                    mCddaDownX = me.getX();
                    mCddaDownY = me.getY();
                    return true;
                }
                if (act == MotionEvent.ACTION_MOVE) {
                    int code = cddaDirectionCode(me.getX() - mCddaDownX,
                            me.getY() - mCddaDownY);
                    if (code != mCddaRepeatCode) {
                        cddaStopRepeat();
                        mCddaRepeatCode = code;
                        if (code != 0 && LatinIME.sKeyboardSettings.cddaRepeat) {
                            mCddaHandler.postDelayed(mCddaRepeatTask,
                                    Math.max(50, LatinIME.sKeyboardSettings.cddaRepeatMs));
                        }
                    }
                    return true;
                }
                if (act == MotionEvent.ACTION_UP) {
                    cddaStopRepeat();
                    int code = cddaDirectionCode(me.getX() - mCddaDownX,
                            me.getY() - mCddaDownY);
                    mKeyboardActionListener.onKey(code == 0 ? -310 : code, null, -1, -1);
                    return true;
                }
                if (act == MotionEvent.ACTION_CANCEL) return true;
            }
        }
        return onTouchEvent(me, false);
    }""")

# Обробка кодів у IME
CDDA_IME = """        if (primaryCode >= -307 && primaryCode <= -300) {
            int[] cd = { KeyEvent.KEYCODE_Y, KeyEvent.KEYCODE_K, KeyEvent.KEYCODE_U,
                    KeyEvent.KEYCODE_H, KeyEvent.KEYCODE_L, KeyEvent.KEYCODE_B,
                    KeyEvent.KEYCODE_J, KeyEvent.KEYCODE_N };
            sendDownUpKeyEvents(cd[-300 - primaryCode]);
            return;
        }
        if (primaryCode == -310) {
            sendDownUpKeyEvents(KeyEvent.KEYCODE_PERIOD);
            return;
        }
        if (primaryCode == -211) {
            SharedPreferences sp = PreferenceManager.getDefaultSharedPreferences(this);
            boolean next = !sp.getBoolean("pref_cdda_mode", false);
            sp.edit().putBoolean("pref_cdda_mode", next).apply();
            sKeyboardSettings.cddaMode = next;
            return;
        }
        if (primaryCode == -210) {
            boolean wantUk = true;
            Locale cur = mLanguageSwitcher.getInputLocale();
            if (cur != null && "uk".equals(cur.getLanguage())) wantUk = false;
            for (int i = 0; i < 12; i++) {
                Locale l = mLanguageSwitcher.getInputLocale();
                boolean isUk = l != null && "uk".equals(l.getLanguage());
                if (isUk == wantUk) break;
                mLanguageSwitcher.next();
            }
            int kbMode = mKeyboardSwitcher.getKeyboardMode();
            reloadKeyboards();
            mKeyboardSwitcher.makeKeyboards(true);
            mKeyboardSwitcher.setKeyboardMode(kbMode, 0, mEnableVoiceButton && mEnableVoice);
            initSuggest(mLanguageSwitcher.getInputLanguage());
            mAutoCapActive = mAutoCapPref && mLanguageSwitcher.allowAutoCap();
            mDeadKeysActive = mLanguageSwitcher.allowDeadKeys();
            updateShiftKeyState(getCurrentInputEditorInfo());
            setCandidatesViewShown(isPredictionOn());
            mLanguageSwitcher.persist();
            return;
        }
"""
IME_JAVA = P + "LatinIME.java"

# Поки джойстик увімкнено — інші жестові дії (swipe) не працюють.
rep(IME_JAVA, "    public boolean swipeUp() {",
"""    public boolean swipeUp() {
        if (sKeyboardSettings.cddaMode) return false;""")
rep(IME_JAVA, "    public boolean swipeDown() {",
"""    public boolean swipeDown() {
        if (sKeyboardSettings.cddaMode) return false;""")
rep(IME_JAVA, "    public boolean swipeLeft() {",
"""    public boolean swipeLeft() {
        if (sKeyboardSettings.cddaMode) return false;""")
rep(IME_JAVA, "    public boolean swipeRight() {",
"""    public boolean swipeRight() {
        if (sKeyboardSettings.cddaMode) return false;""")

rep(IME_JAVA, '        long when = SystemClock.uptimeMillis();', CDDA_IME + '        long when = SystemClock.uptimeMillis();')

# Дві клавіші-перемикачі в qwerty
QB = "app/src/main/res/xml/kbd_qwerty.xml"
t = rd(QB)
anchor = """        <Key
            android:codes="@integer/key_return"
            android:keyIcon="@drawable/sym_keyboard_return"
            android:iconPreview="@drawable/sym_keyboard_feedback_return"
            android:keyWidth="20%p"
            android:isModifier="true"
            android:keyEdgeFlags="right" />"""
if anchor not in t:
    sys.exit("НЕ ЗНАЙДЕНО конекст для клавіш UA/CDDA в kbd_qwerty.xml")
t = t.replace(anchor, """        <Key
            android:codes="-210"
            android:keyLabel="UA"
            android:keyWidth="10%p" />
        <Key
            android:codes="-211"
            android:keyLabel="CDDA"
            android:keyWidth="12%p" />
""" + anchor, 1)
wr(QB, t)

# --- Мова застосунку: English за замовчуванням, укр через налаштування
wr(P + "LocaleHelper.java", r"""package org.pocketworkstation.pckeyboard;

import android.content.Context;
import android.content.SharedPreferences;
import android.preference.PreferenceManager;
import java.util.Locale;

public final class LocaleHelper {
    private LocaleHelper() {}

    /** Saved UI language; English until the user explicitly chooses Ukrainian. */
    public static String saved(Context c) {
        SharedPreferences sp = PreferenceManager.getDefaultSharedPreferences(c);
        String tag = sp.getString("app_language", null);
        // One-time migration: earlier builds could persist uk by accident.
        if (!sp.contains("app_language_init_v2")) {
            tag = "en";
            sp.edit().putString("app_language", tag).putBoolean("app_language_init_v2", true).commit();
        } else if (tag == null || (!tag.equals("en") && !tag.equals("uk"))) {
            tag = "en";
            sp.edit().putString("app_language", tag).commit();
        }
        return tag;
    }

    /** Wrap a context so resources are already in the chosen language. */
    public static Context wrap(Context base) {
        Locale locale = new Locale(saved(base));
        Locale.setDefault(locale);
        // Override ONLY the locale. Copying the current configuration would
        // freeze portrait orientation and width after the IME service starts.
        android.content.res.Configuration conf = new android.content.res.Configuration();
        conf.setLocale(locale);
        return base.createConfigurationContext(conf);
    }
}""" )

wr(P + "GlassApp.java", r"""package org.pocketworkstation.pckeyboard;

import android.app.Application;
import android.content.Context;

public class GlassApp extends Application {
    @Override
    protected void attachBaseContext(Context base) {
        super.attachBaseContext(LocaleHelper.wrap(base));
    }
}""" )

wr(M, rd(M).replace("<application ", '<application android:name=".GlassApp" ', 1))

# Усі екрани мають стартувати з тією самою мовою, що й сервіс
for name in ("Main", "InputLanguageSelection", "PrefScreenActions", "PrefScreenView", "PrefScreenFeedback"):
    f = P + name + ".java"
    t = rd(f)
    pat = re.compile(r'(public class ' + re.escape(name) + r' extends [\s\S]*?\{)')
    if not pat.search(t): sys.exit("НЕ ЗНАЙДЕНО клас для мови: " + name)
    wr(f, pat.sub(lambda m: m.group(1) + """
    @Override
    protected void attachBaseContext(android.content.Context base) {
        super.attachBaseContext(LocaleHelper.wrap(base));
    }
""", t, count=1))

SET = P + "LatinIMESettings.java"
rep(SET,
    "    @Override\n    protected void onCreate(Bundle icicle) {",
    """    @Override
    protected void attachBaseContext(android.content.Context base) {
        super.attachBaseContext(LocaleHelper.wrap(base));
    }

    @Override
    protected void onCreate(Bundle icicle) {""")
rep(SET,
    "        super.onCreate(icicle);\n        addPreferencesFromResource(R.xml.prefs);",
    """        super.onCreate(icicle);
        addPreferencesFromResource(R.xml.prefs);
        Preference languagePref = findPreference("app_language");
        if (languagePref != null) {
            if (android.os.Build.VERSION.SDK_INT >= 33) {
                final android.app.LocaleManager lm = getSystemService(android.app.LocaleManager.class);
                ((ListPreference) languagePref).setValue(LocaleHelper.saved(this));
                languagePref.setOnPreferenceChangeListener(new Preference.OnPreferenceChangeListener() {
                    public boolean onPreferenceChange(Preference p, Object v) {
                        String code = (String) v;
                        android.preference.PreferenceManager.getDefaultSharedPreferences(LatinIMESettings.this)
                                .edit().putString("app_language", code).commit();
                        lm.setApplicationLocales(android.os.LocaleList.forLanguageTags(code));
                        recreate();
                        return true;
                    }
                });
            } else {
                getPreferenceScreen().removePreference(languagePref);
            }
        }
        Preference helpPref = findPreference("pref_cdda_help");
        if (helpPref != null) {
            helpPref.setOnPreferenceClickListener(new Preference.OnPreferenceClickListener() {
                public boolean onPreferenceClick(Preference p) {
                    new android.app.AlertDialog.Builder(LatinIMESettings.this)
                            .setTitle(R.string.glass_cdda_help)
                            .setMessage(R.string.glass_cdda_help_text)
                            .setPositiveButton(android.R.string.ok, null)
                            .show();
                    return true;
                }
            });
        }
        Preference presetPref = findPreference("pref_cdda_preset");
        if (presetPref != null) {
            presetPref.setOnPreferenceClickListener(new Preference.OnPreferenceClickListener() {
                public boolean onPreferenceClick(Preference p) {
                    SharedPreferences sp = android.preference.PreferenceManager
                            .getDefaultSharedPreferences(LatinIMESettings.this);
                    SharedPreferences.Editor ed = sp.edit();
                    ed.putString("pref_label_opacity", "0");
                    ed.putString("pref_keyboard_opacity", "5");
                    ed.putString("pref_bg_opacity", "5");
                    ed.putString("pref_fill_opacity", "5");
                    ed.putString("pref_outline_opacity", "5");
                    ed.putString("pref_popup_opacity", "20");
                    ed.commit();
                    android.widget.Toast.makeText(LatinIMESettings.this,
                            R.string.glass_cdda_preset_done, android.widget.Toast.LENGTH_SHORT).show();
                    return true;
                }
            });
        }""")

rep(IME_JAVA,
    "    @Override\n    public void onCreate() {",
    """    @Override
    protected void attachBaseContext(android.content.Context base) {
        super.attachBaseContext(LocaleHelper.wrap(base));
    }

    @Override
    public void onCreate() {""")

# --- Переосмислені налаштування: логічні категорії, без дублювань
def reorg_prefs():
    import xml.etree.ElementTree as ET
    AND = "{http://schemas.android.com/apk/res/android}"
    ET.register_namespace("android", AND[1:-1])
    ET.register_namespace("hk", "http://schemas.android.com/apk/res-auto")
    tree = ET.parse(X)
    root = tree.getroot()

    def find(key):
        for parent in root.iter():
            for child in list(parent):
                if child.get(AND + "key") == key:
                    return parent, child
        return None, None

    def move(key, container):
        parent, child = find(key)
        if child is not None:
            parent.remove(child)
            container.append(child)

    def category(container, title, key):
        parent, existing = find(key)
        if existing is not None:
            return existing
        c = ET.Element("PreferenceCategory", {AND + "title": title, AND + "key": key})
        container.append(c)
        return c

    _, glass = find("glass_screen")
    general = ET.Element("PreferenceCategory", {AND + "title": "@string/glass_cat_general"})
    root.insert(list(root).index(glass), general)
    move("app_language", general)

    trans = category(glass, "@string/glass_cat_transparency", "glass_cat_transparency")
    letters = category(glass, "@string/glass_cat_letters", "glass_cat_letters")
    shapes = category(glass, "@string/glass_cat_keys", "glass_cat_keys")
    cdda = category(glass, "@string/glass_cat_cdda", "glass_cat_cdda")

    for key in ("pref_keyboard_opacity", "pref_bg_opacity", "pref_popup_opacity",
                "pref_overlay_mode"):
        move(key, trans)
    for key in ("pref_solid_keys", "pref_label_opacity", "pref_label_outline_width", "pref_label_outline_color",
                "pref_label_outline_opacity", "pref_label_color", "pref_color_preset"):
        move(key, letters)
    for key in ("pref_own_style", "pref_fill_opacity", "pref_fill_color", "pref_outline_width",
                "pref_outline_opacity", "pref_outline_color", "pref_corner_radius"):
        move(key, shapes)
    for key in ("pref_cdda_mode", "pref_cdda_threshold", "pref_cdda_repeat",
                "pref_cdda_repeat_ms", "pref_cdda_help", "pref_cdda_preset"):
        move(key, cdda)

    keep = {"glass_cat_transparency", "glass_cat_letters", "glass_cat_keys", "glass_cat_cdda"}
    for child in list(glass):
        if (child.tag.endswith("PreferenceCategory") and len(child) == 0
                and child.get(AND + "key") not in keep):
            glass.remove(child)

    for el in root.iter():
        key = el.get(AND + "key")
        if key == "pref_outline_color":
            el.set(AND + "title", "@string/glass_key_outline_color")
        if key in ("pref_fill_color", "pref_fill_opacity", "pref_outline_color",
                   "pref_outline_width", "pref_outline_opacity", "pref_corner_radius"):
            el.set(AND + "dependency", "pref_own_style")

    tree.write(X, encoding="utf-8", xml_declaration=True)

reorg_prefs()

# Поворот екрана: getMaxWidth() може бути застарілим у onConfigurationChanged.
KS="app/src/main/java/org/pocketworkstation/pckeyboard/KeyboardSwitcher.java"
ks=rd(KS)
oldks="""    public void makeKeyboards(boolean forceCreate) {
        mFullMode = LatinIME.sKeyboardSettings.keyboardMode;
        mSymbolsId = makeSymbolsId(mHasVoice && !mVoiceOnPrimary);
        mSymbolsShiftedId = makeSymbolsShiftedId(mHasVoice && !mVoiceOnPrimary);

        if (forceCreate)
            mKeyboards.clear();
        // Configuration change is coming after the keyboard gets recreated. So
        // don't rely on that.
        // If keyboards have already been made, check if we have a screen width
        // change and
        // create the keyboard layouts again at the correct orientation
        int displayWidth = mInputMethodService.getMaxWidth();
        if (displayWidth == mLastDisplayWidth)
            return;
        mLastDisplayWidth = displayWidth;
        if (!forceCreate)
            mKeyboards.clear();
    }"""
newks="""    public void makeKeyboards(boolean forceCreate) {
        mFullMode = LatinIME.sKeyboardSettings.keyboardMode;
        mSymbolsId = makeSymbolsId(mHasVoice && !mVoiceOnPrimary);
        mSymbolsShiftedId = makeSymbolsShiftedId(mHasVoice && !mVoiceOnPrimary);

        if (forceCreate) mKeyboards.clear();
        // Use DisplayMetrics, not getMaxWidth(): stale during onConfigurationChanged.
        int displayWidth = mInputMethodService.getResources().getDisplayMetrics().widthPixels;
        if (displayWidth == mLastDisplayWidth && !forceCreate) return;
        mLastDisplayWidth = displayWidth;
        if (!forceCreate) mKeyboards.clear();
    }"""
if oldks in ks:
    wr(KS, ks.replace(oldks, newks))

# cddaStopRepeat hook
rep(V,
    "    public void onDetachedFromWindow() {\n        super.onDetachedFromWindow();",
    """    public void onDetachedFromWindow() {
        cddaStopRepeat();
        super.onDetachedFromWindow();""")

assert "android.content.res.Configuration();" in rd(P + "LocaleHelper.java")

print("Glass/CDDA додатки застосовано")
