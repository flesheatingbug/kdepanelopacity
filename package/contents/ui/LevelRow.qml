// "Label ............ 60%" + slider + flat preset pills.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents3

ColumnLayout {
    id: row

    property string title
    property int value
    signal picked(int newValue)

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true
    opacity: enabled ? 1 : 0.5

    RowLayout {
        Layout.fillWidth: true
        PlasmaComponents3.Label {
            text: row.title
            Layout.fillWidth: true
            elide: Text.ElideRight
        }
        PlasmaComponents3.Label {
            text: i18n("%1%", row.value)
            font.bold: true
            font.features: { "tnum": 1 }
        }
    }

    CleanSlider {
        Layout.fillWidth: true
        value: row.value
        onMoved: (v) => row.picked(v)
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 0

        Repeater {
            model: [0, 25, 50, 75, 100]

            delegate: Item {
                id: pill
                required property int modelData
                readonly property bool active: row.value === modelData

                Layout.fillWidth: true
                implicitHeight: label.implicitHeight + Kirigami.Units.smallSpacing * 2

                Rectangle {
                    anchors.fill: parent
                    anchors.margins: 2
                    radius: Kirigami.Units.cornerRadius ?? 4
                    color: Kirigami.Theme.highlightColor
                    opacity: pill.active ? 0.28 : (hover.containsMouse ? 0.12 : 0)
                    Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                }

                PlasmaComponents3.Label {
                    id: label
                    anchors.centerIn: parent
                    text: i18n("%1%", pill.modelData)
                    font: Kirigami.Theme.smallFont
                    opacity: pill.active ? 1 : 0.8
                }

                MouseArea {
                    id: hover
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: row.picked(pill.modelData)
                }
            }
        }
    }
}
