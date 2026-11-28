// A thin, minimal 0–100 slider: track, accent fill, round handle.
// Drawn by hand so it looks the same under every Plasma style.
import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: slider

    property int value: 0
    property int from: 0
    property int to: 100
    signal moved(int newValue)

    readonly property real ratio: (value - from) / Math.max(1, to - from)
    readonly property color accent: Kirigami.Theme.highlightColor
    readonly property int handleSize: Math.round(Kirigami.Units.gridUnit * 0.95)

    implicitHeight: handleSize + 6
    implicitWidth: Kirigami.Units.gridUnit * 12
    activeFocusOnTab: true
    opacity: enabled ? 1 : 0.45

    function setFromX(px) {
        const usable = width - handleSize;
        const r = Math.max(0, Math.min(1, (px - handleSize / 2) / Math.max(1, usable)));
        const v = Math.round(from + r * (to - from));
        if (v !== value) {
            moved(v);
        }
    }

    function step(delta) {
        const v = Math.max(from, Math.min(to, value + delta));
        if (v !== value) {
            moved(v);
        }
    }

    // Track
    Rectangle {
        id: track
        anchors.verticalCenter: parent.verticalCenter
        x: slider.handleSize / 2
        width: parent.width - slider.handleSize
        height: 4
        radius: 2
        color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g,
                       Kirigami.Theme.textColor.b, 0.18)
    }
    // Fill
    Rectangle {
        anchors.verticalCenter: parent.verticalCenter
        x: track.x
        width: track.width * slider.ratio
        height: 4
        radius: 2
        color: slider.accent
    }
    // Handle
    Rectangle {
        id: handle
        width: slider.handleSize
        height: width
        radius: width / 2
        anchors.verticalCenter: parent.verticalCenter
        x: track.width * slider.ratio
        color: Kirigami.Theme.backgroundColor
        border.width: 2
        border.color: slider.accent
        scale: dragArea.pressed ? 1.15 : (dragArea.containsMouse || slider.activeFocus ? 1.07 : 1)
        Behavior on scale { NumberAnimation { duration: Kirigami.Units.shortDuration } }

        Rectangle {
            anchors.centerIn: parent
            width: parent.width * 0.42
            height: width
            radius: width / 2
            color: slider.accent
            opacity: dragArea.pressed ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
        }
    }

    MouseArea {
        id: dragArea
        anchors.fill: parent
        hoverEnabled: true
        preventStealing: true
        cursorShape: Qt.PointingHandCursor
        onPressed: (mouse) => { slider.forceActiveFocus(); slider.setFromX(mouse.x); }
        onPositionChanged: (mouse) => { if (pressed) slider.setFromX(mouse.x); }
        onWheel: (wheel) => {
            if (wheel.angleDelta.y > 0) slider.step(1);
            else if (wheel.angleDelta.y < 0) slider.step(-1);
        }
    }

    Keys.onLeftPressed: step(-1)
    Keys.onRightPressed: step(1)
    Keys.onDownPressed: step(-1)
    Keys.onUpPressed: step(1)
    Keys.onPressed: (event) => {
        if (event.key === Qt.Key_PageUp) { step(10); event.accepted = true; }
        else if (event.key === Qt.Key_PageDown) { step(-10); event.accepted = true; }
        else if (event.key === Qt.Key_Home) { moved(from); event.accepted = true; }
        else if (event.key === Qt.Key_End) { moved(to); event.accepted = true; }
    }
}
