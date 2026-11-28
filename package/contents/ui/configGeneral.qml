import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: page

    property bool cfg_active
    property int cfg_normalOpacity
    property bool cfg_adaptive
    property bool cfg_includeTouching
    property int cfg_maximizedOpacity
    property int cfg_wheelStep
    property bool cfg_animate
    property bool cfg_showIcon
    property bool cfg_disableBlur

    Kirigami.FormLayout {
        QQC2.CheckBox {
            Kirigami.FormData.label: i18n("Panel opacity:")
            text: i18n("Controlled by this widget")
            checked: page.cfg_active
            onToggled: page.cfg_active = checked
        }

        RowLayout {
            Kirigami.FormData.label: i18n("Opacity:")
            enabled: page.cfg_active
            QQC2.Slider {
                Layout.preferredWidth: Kirigami.Units.gridUnit * 14
                from: 0; to: 100; stepSize: 1
                value: page.cfg_normalOpacity
                onMoved: page.cfg_normalOpacity = Math.round(value)
            }
            QQC2.Label {
                text: i18n("%1%", page.cfg_normalOpacity)
                Layout.minimumWidth: Kirigami.Units.gridUnit * 2.5
            }
        }

        QQC2.CheckBox {
            enabled: page.cfg_active
            text: i18n("Use a different opacity when a window is maximised")
            checked: page.cfg_adaptive
            onToggled: page.cfg_adaptive = checked
        }

        QQC2.CheckBox {
            enabled: page.cfg_active && page.cfg_adaptive
            text: i18n("Also when a window touches the panel (tiled or snapped)")
            checked: page.cfg_includeTouching
            onToggled: page.cfg_includeTouching = checked
        }

        RowLayout {
            Kirigami.FormData.label: i18n("When maximised:")
            enabled: page.cfg_active && page.cfg_adaptive
            QQC2.Slider {
                Layout.preferredWidth: Kirigami.Units.gridUnit * 14
                from: 0; to: 100; stepSize: 1
                value: page.cfg_maximizedOpacity
                onMoved: page.cfg_maximizedOpacity = Math.round(value)
            }
            QQC2.Label {
                text: i18n("%1%", page.cfg_maximizedOpacity)
                Layout.minimumWidth: Kirigami.Units.gridUnit * 2.5
            }
        }

        QQC2.CheckBox {
            Kirigami.FormData.label: i18n("Blur:")
            enabled: page.cfg_active
            text: i18n("Turn off blur behind the panel")
            checked: page.cfg_disableBlur
            onToggled: page.cfg_disableBlur = checked
        }

        Item { Kirigami.FormData.isSection: true }

        QQC2.SpinBox {
            Kirigami.FormData.label: i18n("Scroll wheel step:")
            from: 1; to: 25
            value: page.cfg_wheelStep
            onValueModified: page.cfg_wheelStep = value
            textFromValue: (v) => i18n("%1%", v)
            valueFromText: (t) => parseInt(t)
        }

        QQC2.CheckBox {
            Kirigami.FormData.label: i18n("Panel icon:")
            text: i18n("Show icon in panel")
            checked: page.cfg_showIcon
            onToggled: page.cfg_showIcon = checked
        }
        QQC2.Label {
            visible: !page.cfg_showIcon
            Layout.maximumWidth: Kirigami.Units.gridUnit * 20
            wrapMode: Text.WordWrap
            opacity: 0.7
            text: i18n("While hidden, the widget takes no space. Enter Edit Mode to see it again, or set a keyboard shortcut to open its popup.")
        }

        QQC2.CheckBox {
            text: i18n("Animate changes")
            checked: page.cfg_animate
            onToggled: page.cfg_animate = checked
        }
    }
}
