/*
    Panel Opacity — set the opacity of the Plasma panel this widget sits on.

    How it works: the panel view (plasma-desktop's views/Panel.qml) draws two
    kinds of background: the theme's translucent one ("widgets/panel-background")
    and the solid one ("solid/widgets/panel-background", opacity bound to
    panelOpacity). We use Binding elements to force panelOpacity to 1 (solid
    background showing) and then drive the solid background's opacity ourselves.
    Binding elements restore Plasma's own bindings when disabled or destroyed,
    so turning the widget off or removing it hands control straight back.

    SPDX-License-Identifier: GPL-2.0-or-later
*/
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents3
import org.kde.plasma.extras as PlasmaExtras
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager

PlasmoidItem {
    id: root

    readonly property var cfg: Plasmoid.configuration

    // --- Panel discovery ---------------------------------------------------
    property Item panelRoot: null
    property Item solidBg1: null
    property Item solidBg2: null
    property Item transBg1: null
    property Item transBg2: null
    property int findAttempts: 0
    property bool finding: false

    readonly property bool controlling: cfg.active && panelRoot !== null
    readonly property bool killBlur: controlling && cfg.disableBlur
    // The panel containment's Applet object; plasmashell turns blur/contrast off
    // when its backgroundHints are NoBackground.
    readonly property var panelApplet: panelRoot && panelRoot.containment ? panelRoot.containment.plasmoid : null

    // Icon is hidden unless enabled, or the panel is in Edit Mode, or the popup is open.
    readonly property bool editMode: Plasmoid.containment?.corona?.editMode ?? false
    readonly property bool iconShown: cfg.showIcon || editMode || expanded

    // --- Opacity state -----------------------------------------------------
    // Our own check from the window list (maximised / fullscreen / edge near panel)
    property bool windowMaximized: false
    // Plasma's own flag (what its Adaptive mode uses); true when a window touches the panel
    readonly property bool plasmaTouching: panelRoot !== null && panelRoot.touchingWindow === true
    // Meta+D (Show Desktop) hides windows without minimising them; ignore them then.
    readonly property bool showingDesktop: showDesktopWatcher.item ? showDesktopWatcher.item.showing : false
    readonly property bool windowTrigger: !showingDesktop
        && (windowMaximized || (cfg.includeTouching && plasmaTouching))
    property int windowsSeen: 0
    readonly property bool usingMaximized: cfg.adaptive && windowTrigger
    readonly property int targetPercent: usingMaximized ? cfg.maximizedOpacity : cfg.normalOpacity
    property real currentOpacity: targetPercent / 100

    Behavior on currentOpacity {
        enabled: root.cfg.animate
        NumberAnimation {
            id: opacityAnim
            duration: Kirigami.Units.longDuration
            easing.type: Easing.OutCubic
        }
    }

    preferredRepresentation: compactRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    toolTipMainText: i18n("Panel Opacity")
    toolTipSubText: !panelRoot ? i18n("Not on a panel")
        : !cfg.active ? i18n("Off — Plasma's own setting is in use")
        : i18n("%1%%2\nScroll to adjust, middle-click to turn off",
               targetPercent, usingMaximized ? i18n(" (window maximised or touching)") : "")

    function findPanel() {
        finding = true;
        // Drop old targets first: the Bindings restore Plasma's own values
        // synchronously, so the background items have their real imagePaths again.
        panelRoot = null;
        solidBg1 = null; solidBg2 = null;
        transBg1 = null; transBg2 = null;

        let p = root.parent;
        while (p) {
            // Panel.qml's root item is the one with both of these.
            if (p.panelOpacity !== undefined && p.containment !== undefined) {
                break;
            }
            p = p.parent;
        }

        let solids = [];
        let trans = [];
        if (p) {
            const kids = p.children;
            for (let i = 0; i < kids.length; ++i) {
                const c = kids[i];
                if (!c || c.imagePath === undefined) {
                    continue;
                }
                const path = String(c.imagePath);
                if (path === "solid/widgets/panel-background") {
                    solids.push(c);
                } else if (path === "widgets/panel-background") {
                    trans.push(c);
                }
            }
        }

        solidBg1 = solids.length > 0 ? solids[0] : null;
        solidBg2 = solids.length > 1 ? solids[1] : null;
        transBg1 = trans.length > 0 ? trans[0] : null;
        transBg2 = trans.length > 1 ? trans[1] : null;
        panelRoot = (p && solids.length > 0) ? p : null;
        finding = false;

        if (!panelRoot && findAttempts < 60) {
            findAttempts++;
            findTimer.restart();
        }
    }

    function nudge(direction) {
        const key = usingMaximized ? "maximizedOpacity" : "normalOpacity";
        const next = Math.max(0, Math.min(100, cfg[key] + direction * cfg.wheelStep));
        cfg[key] = next;
        if (!cfg.active) {
            cfg.active = true;
        }
    }

    Timer {
        id: findTimer
        interval: 1000
        onTriggered: root.findPanel()
    }

    Component.onCompleted: findTimer.start()
    onPanelRootChanged: {
        // The panel view can be rebuilt (screen sleep, monitor change); its old
        // items get destroyed and this goes null. Go and find the new one.
        if (!panelRoot && !finding) {
            findAttempts = 0;
            findTimer.restart();
        }
        updateMaximized();
    }
    onParentChanged: {
        findAttempts = 0;
        findTimer.restart();
    }

    // --- The actual override (auto-restores when "when" goes false) ---------
    Binding {
        target: root.panelRoot
        property: "panelOpacity"
        value: 1
        when: root.controlling
        restoreMode: Binding.RestoreBindingOrValue
    }
    Binding {
        target: root.solidBg1
        property: "opacity"
        value: root.currentOpacity
        when: root.controlling && root.solidBg1 !== null
        restoreMode: Binding.RestoreBindingOrValue
    }
    Binding {
        target: root.solidBg2
        property: "opacity"
        value: root.currentOpacity
        when: root.controlling && root.solidBg2 !== null
        restoreMode: Binding.RestoreBindingOrValue
    }

    // Panel.qml sets panelOpacity with plain assignments when the panel's state
    // changes (window touching, floating, opacity mode). That overrides our
    // Binding, so put it straight back. Also re-check every few seconds as a
    // safety net in case anything else slips through.
    Connections {
        target: root.panelRoot
        enabled: root.controlling
        function onPanelOpacityChanged() { root.reassert(); }
    }
    Connections {
        target: root.solidBg1
        enabled: root.controlling
        function onOpacityChanged() { root.reassert(); }
        function onVisibleChanged() { root.reassert(); }
    }
    Connections {
        target: root.solidBg2
        enabled: root.controlling
        function onOpacityChanged() { root.reassert(); }
        function onVisibleChanged() { root.reassert(); }
    }
    Timer {
        interval: 3000
        repeat: true
        running: root.controlling
        onTriggered: root.reassert()
    }
    Timer {
        interval: 1000
        repeat: true
        running: root.controlling && root.cfg.adaptive
        onTriggered: root.updateMaximized()
    }

    function reassert() {
        if (!controlling || !panelRoot) {
            return;
        }
        if (panelRoot.panelOpacity !== 1) {
            panelRoot.panelOpacity = 1;
        }
        // While animating we leave the value alone; afterwards it must match.
        if (!opacityAnim.running) {
            if (solidBg1 && Math.abs(solidBg1.opacity - currentOpacity) > 0.01) {
                solidBg1.opacity = currentOpacity;
            }
            if (solidBg2 && Math.abs(solidBg2.opacity - currentOpacity) > 0.01) {
                solidBg2.opacity = currentOpacity;
            }
        }
        if (killBlur) {
            if (panelApplet && panelApplet.backgroundHints !== PlasmaCore.Types.NoBackground) {
                panelApplet.backgroundHints = PlasmaCore.Types.NoBackground;
            }
            const fix = (item, path) => { if (item && item.imagePath !== path) item.imagePath = path; };
            fix(solidBg1, "solid/widgets/panel-background");
            fix(solidBg2, "solid/widgets/panel-background");
            fix(transBg1, "widgets/panel-background");
            fix(transBg2, "widgets/panel-background");
        }
    }

    // --- Blur override ------------------------------------------------------
    // 1) Tell plasmashell the panel has no background -> it disables blur + contrast.
    Binding {
        target: root.panelApplet
        property: "backgroundHints"
        value: PlasmaCore.Types.NoBackground
        when: root.killBlur && root.panelApplet !== null
        restoreMode: Binding.RestoreBindingOrValue
    }
    // 2) Panel.qml blanks its backgrounds for NoBackground; put them back
    //    so the panel still draws (and keeps its margins).
    Binding {
        target: root.solidBg1; property: "imagePath"
        value: "solid/widgets/panel-background"
        when: root.killBlur && root.solidBg1 !== null
        restoreMode: Binding.RestoreBindingOrValue
    }
    Binding {
        target: root.solidBg2; property: "imagePath"
        value: "solid/widgets/panel-background"
        when: root.killBlur && root.solidBg2 !== null
        restoreMode: Binding.RestoreBindingOrValue
    }
    Binding {
        target: root.transBg1; property: "imagePath"
        value: "widgets/panel-background"
        when: root.killBlur && root.transBg1 !== null
        restoreMode: Binding.RestoreBindingOrValue
    }
    Binding {
        target: root.transBg2; property: "imagePath"
        value: "widgets/panel-background"
        when: root.killBlur && root.transBg2 !== null
        restoreMode: Binding.RestoreBindingOrValue
    }

    // --- Maximised-window detection -----------------------------------------
    Loader {
        id: showDesktopWatcher
        source: "ShowingDesktop.qml"
    }

    TaskManager.VirtualDesktopInfo { id: virtualDesktopInfo }
    TaskManager.ActivityInfo { id: activityInfo }

    TaskManager.TasksModel {
        id: tasksModel
        sortMode: TaskManager.TasksModel.SortDisabled
        groupMode: TaskManager.TasksModel.GroupDisabled
        virtualDesktop: virtualDesktopInfo.currentDesktop
        activity: activityInfo.currentActivity
        screenGeometry: Plasmoid.containment.screenGeometry
        filterByVirtualDesktop: true
        filterByScreen: true
        filterByActivity: true

        onDataChanged: root.updateMaximized()
        onCountChanged: root.updateMaximized()
        onRowsInserted: root.updateMaximized()
        onRowsRemoved: root.updateMaximized()
        onModelReset: root.updateMaximized()
        onLayoutChanged: root.updateMaximized()
        onVirtualDesktopChanged: root.updateMaximized()
        onActivityChanged: root.updateMaximized()
        onScreenGeometryChanged: root.updateMaximized()
    }

    // True if the window's edge reaches the panel (tiled or snapped windows).
    function touchesPanel(g) {
        if (!g || !panelRoot) {
            return false;
        }
        const scr = Plasmoid.containment.screenGeometry;
        const vertical = Plasmoid.formFactor === PlasmaCore.Types.Vertical;
        const thickness = vertical ? panelRoot.width : panelRoot.height;
        const reach = thickness + Kirigami.Units.gridUnit; // allow small tiling gaps
        switch (Plasmoid.location) {
        case PlasmaCore.Types.BottomEdge:
            return g.y + g.height >= scr.y + scr.height - reach;
        case PlasmaCore.Types.TopEdge:
            return g.y <= scr.y + reach;
        case PlasmaCore.Types.LeftEdge:
            return g.x <= scr.x + reach;
        case PlasmaCore.Types.RightEdge:
            return g.x + g.width >= scr.x + scr.width - reach;
        }
        return false;
    }

    function updateMaximized() {
        windowsSeen = tasksModel.count;
        if (!cfg.adaptive) {
            windowMaximized = false;
            return;
        }
        for (let i = 0; i < tasksModel.count; ++i) {
            const idx = tasksModel.makeModelIndex(i);
            if (tasksModel.data(idx, TaskManager.AbstractTasksModel.IsMinimized)) {
                continue;
            }
            if (tasksModel.data(idx, TaskManager.AbstractTasksModel.IsMaximized)
                    || tasksModel.data(idx, TaskManager.AbstractTasksModel.IsFullScreen)) {
                windowMaximized = true;
                return;
            }
            if (cfg.includeTouching
                    && touchesPanel(tasksModel.data(idx, TaskManager.AbstractTasksModel.Geometry))) {
                windowMaximized = true;
                return;
            }
        }
        windowMaximized = false;
    }

    Connections {
        target: root.cfg
        function onAdaptiveChanged() { root.updateMaximized(); }
        function onIncludeTouchingChanged() { root.updateMaximized(); }
    }

    // --- Panel icon --------------------------------------------------------
    compactRepresentation: MouseArea {
        id: compact

        property int wheelDelta: 0

        readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        readonly property int size: root.iconShown ? (vertical ? width : height) : 0

        Layout.minimumWidth: vertical ? 0 : size
        Layout.preferredWidth: vertical ? -1 : size
        Layout.maximumWidth: vertical ? -1 : size
        Layout.minimumHeight: vertical ? size : 0
        Layout.preferredHeight: vertical ? size : -1
        Layout.maximumHeight: vertical ? size : -1
        enabled: root.iconShown
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton | Qt.MiddleButton

        onClicked: (mouse) => {
            if (mouse.button === Qt.MiddleButton) {
                root.cfg.active = !root.cfg.active;
            } else {
                root.expanded = !root.expanded;
            }
        }

        onWheel: (wheel) => {
            wheelDelta += wheel.angleDelta.y;
            while (wheelDelta >= 120) { wheelDelta -= 120; root.nudge(1); }
            while (wheelDelta <= -120) { wheelDelta += 120; root.nudge(-1); }
        }

        // Two overlapping squares; the front one fills with the current opacity.
        Item {
            id: glyph
            anchors.centerIn: parent
            visible: root.iconShown
            width: Math.round(Math.min(parent.width, parent.height) * 0.62)
            height: width
            opacity: compact.containsMouse ? 1 : 0.85

            readonly property color ink: Kirigami.Theme.textColor
            readonly property int stroke: Math.max(1, Math.round(width / 14))
            readonly property real side: width * 0.68

            Rectangle {
                x: 0; y: 0
                width: glyph.side; height: glyph.side
                radius: glyph.stroke * 2
                color: "transparent"
                border.width: glyph.stroke
                border.color: glyph.ink
                opacity: 0.6
            }
            Rectangle {
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                width: glyph.side; height: glyph.side
                radius: glyph.stroke * 2
                color: Qt.rgba(glyph.ink.r, glyph.ink.g, glyph.ink.b,
                               root.controlling ? Math.max(0.08, root.currentOpacity) : 0)
                border.width: glyph.stroke
                border.color: glyph.ink
            }
        }
    }

    // --- Popup ---------------------------------------------------------------
    component OpacityRow: ColumnLayout {
        id: row
        property string title
        property string key
        spacing: 0
        Layout.fillWidth: true

        RowLayout {
            Layout.fillWidth: true
            PlasmaComponents3.Label {
                text: row.title
                Layout.fillWidth: true
            }
            PlasmaComponents3.Label {
                text: i18n("%1%", root.cfg[row.key])
                font.bold: true
            }
        }
        PlasmaComponents3.Slider {
            Layout.fillWidth: true
            from: 0; to: 100; stepSize: 1
            value: root.cfg[row.key]
            onMoved: root.cfg[row.key] = Math.round(value)
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 0
            Repeater {
                model: [0, 25, 50, 75, 100]
                PlasmaComponents3.ToolButton {
                    required property int modelData
                    Layout.fillWidth: true
                    text: i18n("%1%", modelData)
                    checked: root.cfg[row.key] === modelData
                    onClicked: root.cfg[row.key] = modelData
                }
            }
        }
    }

    fullRepresentation: ColumnLayout {
        Layout.preferredWidth: Kirigami.Units.gridUnit * 17
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        spacing: Kirigami.Units.largeSpacing

        RowLayout {
            Layout.fillWidth: true
            PlasmaExtras.Heading {
                level: 4
                text: i18n("Panel opacity")
                Layout.fillWidth: true
            }
            PlasmaComponents3.Switch {
                checked: root.cfg.active
                onToggled: root.cfg.active = checked
            }
        }

        PlasmaComponents3.Label {
            visible: root.panelRoot === null
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            opacity: 0.7
            text: i18n("Put this widget on a panel. It controls the panel it sits on.")
        }

        ColumnLayout {
            Layout.fillWidth: true
            enabled: root.cfg.active
            spacing: Kirigami.Units.largeSpacing

            OpacityRow {
                title: i18n("Normal")
                key: "normalOpacity"
            }

            PlasmaComponents3.CheckBox {
                Layout.fillWidth: true
                text: i18n("Different level when a window is maximised")
                checked: root.cfg.adaptive
                onToggled: root.cfg.adaptive = checked
            }

            PlasmaComponents3.CheckBox {
                visible: root.cfg.adaptive
                Layout.fillWidth: true
                Layout.leftMargin: Kirigami.Units.gridUnit
                text: i18n("…or touches the panel (tiled windows)")
                checked: root.cfg.includeTouching
                onToggled: root.cfg.includeTouching = checked
            }

            OpacityRow {
                visible: root.cfg.adaptive
                title: root.cfg.includeTouching ? i18n("Window maximised or touching") : i18n("Window maximised")
                key: "maximizedOpacity"
            }

            PlasmaComponents3.CheckBox {
                Layout.fillWidth: true
                text: i18n("Turn off blur behind the panel")
                checked: root.cfg.disableBlur
                onToggled: root.cfg.disableBlur = checked
            }

            PlasmaComponents3.Label {
                Layout.fillWidth: true
                opacity: 0.6
                font: Kirigami.Theme.smallFont
                wrapMode: Text.WordWrap
                text: root.usingMaximized ? i18n("A window is maximised or touching — using that level.")
                                          : i18n("Using the normal level right now.")
            }

            PlasmaComponents3.Label {
                Layout.fillWidth: true
                opacity: 0.45
                font: Kirigami.Theme.smallFont
                wrapMode: Text.WordWrap
                text: i18n("Status: panel %1 · %2 windows · maximised %3 · touching %4 · show desktop %5 · now %6%",
                           root.panelRoot ? i18n("found") : i18n("NOT found"),
                           root.windowsSeen,
                           root.windowMaximized ? i18n("yes") : i18n("no"),
                           root.plasmaTouching ? i18n("yes") : i18n("no"),
                           !showDesktopWatcher.item ? i18n("n/a") : (root.showingDesktop ? i18n("on") : i18n("off")),
                           Math.round(root.currentOpacity * 100))
            }
        }

        PlasmaComponents3.CheckBox {
            Layout.fillWidth: true
            text: i18n("Show icon in panel")
            checked: root.cfg.showIcon
            onToggled: root.cfg.showIcon = checked
        }
    }
}
