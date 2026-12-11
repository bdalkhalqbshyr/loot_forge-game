import QtQuick
import QtQuick3D

Item {
    id: root
    property string mode: "hero"
    property string itemKind: "sword"
    property color itemColor: "#bb895e"
    property bool hasHelmet: false
    property bool hasArmor: false
    property bool hasGreaves: false
    property bool hasWeapon: false
    property bool hasShield: false
    property bool hasBoots: false
    property bool hasAccessory: false
    property color weaponColor: "#a7bac1"
    property color armorColor: "#9399ac"
    property color shieldColor: "#bd985f"
    property bool reducedMotion: false
    property real yaw: -14
    property real pitch: 0
    property real sparkPhase: 1
    property bool sparking: false

    function turn(degrees) {
        yaw += degrees
    }

    function spark() {
        if (reducedMotion) {
            sparking = true
            sparkPhase = 0.28
            stillTimer.restart()
        } else {
            sparks.restart()
        }
    }

    Timer { id: stillTimer; interval: 500; onTriggered: root.sparking = false }

    component Part: Model {
        id: part
        property color tint: "#718090"
        property real rough: 0.45
        property real metal: 0.25
        property color emission: "black"
        source: "#Cube"
        materials: PrincipledMaterial {
            baseColor: part.tint
            roughness: part.rough
            metalness: part.metal
            emissiveFactor: Qt.vector3d(part.emission.r, part.emission.g, part.emission.b)
        }
    }

    View3D {
        id: view
        anchors.fill: parent
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Color
            clearColor: "#201920"
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.Medium
        }
        camera: stageCamera
        PerspectiveCamera {
            id: stageCamera
            position: Qt.vector3d(0, 83, root.mode === "hero" ? 345 : 290)
            eulerRotation.x: -10
            fieldOfView: root.mode === "hero" ? 40 : 46
        }
        DirectionalLight {
            eulerRotation: Qt.vector3d(-32, -38, 6)
            color: "#ffdab1"
            ambientColor: "#675568"
            brightness: 1.6
        }
        DirectionalLight { eulerRotation: Qt.vector3d(20, 142, 0); color: "#a172a5"; brightness: 0.9 }
        PointLight { position: Qt.vector3d(85, 85, -55); color: "#f77737"; brightness: 3.2 }

        Part { source: "#Cylinder"; tint: "#332832"; position.y: -45; scale: Qt.vector3d(3.4, 0.12, 3.4) }
        Part { source: "#Cylinder"; tint: "#a46a4e"; position.y: -39; scale: Qt.vector3d(1.75, 0.06, 1.75) }
        Part { source: "#Cylinder"; tint: "#40303a"; position.y: -35; scale: Qt.vector3d(1.65, 0.07, 1.65) }

        Node {
            visible: root.mode === "hero"
            eulerRotation: Qt.vector3d(root.pitch, root.yaw, 0)
            Part { position: Qt.vector3d(0, 45, -1); scale: Qt.vector3d(0.52, 0.66, 0.27); tint: "#51353b" }
            Part { visible: root.hasArmor; position: Qt.vector3d(0, 55, 5); scale: Qt.vector3d(0.61, 0.45, 0.31); tint: root.armorColor }
            Part { visible: root.hasArmor; position: Qt.vector3d(0, 49, 23); scale: Qt.vector3d(0.25, 0.31, 0.04); tint: "#b57a52"; eulerRotation.z: 45 }
            Part { position: Qt.vector3d(0, 29, -16); scale: Qt.vector3d(0.55, 1.05, 0.07); tint: "#753d36"; eulerRotation.x: -10 }
            Part { position: Qt.vector3d(0, 14, 1); scale: Qt.vector3d(0.55, 0.10, 0.31); tint: "#986a4a" }
            Part { source: "#Cylinder"; position: Qt.vector3d(0, 85, 0); scale: Qt.vector3d(0.19, 0.18, 0.19); tint: "#86574f"; metal: 0 }
            Part { source: "#Sphere"; position: Qt.vector3d(0, 104, 0); scale: Qt.vector3d(0.32, 0.36, 0.31); tint: "#aa7160"; metal: 0 }
            Part { source: "#Sphere"; visible: !root.hasHelmet; position: Qt.vector3d(0, 111, -5); scale: Qt.vector3d(0.33, 0.29, 0.30); tint: "#4d3239"; metal: 0 }
            Part { source: "#Sphere"; visible: !root.hasHelmet; position: Qt.vector3d(0, 96, 5); scale: Qt.vector3d(0.228, 0.19, 0.26); tint: "#563943"; metal: 0 }
            Part { visible: !root.hasArmor; position: Qt.vector3d(0, 50, 14); scale: Qt.vector3d(0.08, 0.51, 0.03); tint: "#b47a51"; eulerRotation.z: -29 }
            Part { position: Qt.vector3d(0, 14, 17); scale: Qt.vector3d(0.13, 0.13, 0.032); tint: "#dda86b"; eulerRotation.z: 45 }
            Part { source: "#Sphere"; visible: root.hasHelmet; position: Qt.vector3d(0, 110, -2); scale: Qt.vector3d(0.37, 0.35, 0.37); tint: "#8a95a5" }
            Part { visible: root.hasHelmet; position: Qt.vector3d(0, 101, 14); scale: Qt.vector3d(0.32, 0.13, 0.1); tint: "#343949" }
            Part { position: Qt.vector3d(-7, 104, 14); scale: Qt.vector3d(0.036, 0.022, 0.016); tint: "#382d3a" }
            Part { position: Qt.vector3d(7, 104, 14); scale: Qt.vector3d(0.036, 0.022, 0.016); tint: "#382d3a" }
            Repeater3D {
                model: 2
                delegate: Node {
                    required property int index
                    property int side: index === 0 ? -1 : 1
                    Part { position: Qt.vector3d(parent.side * 34, 57, 0); scale: Qt.vector3d(0.2, 0.19, 0.26); tint: root.hasArmor ? root.armorColor : "#72473f"; eulerRotation.z: parent.side * 14 }
                    Part { position: Qt.vector3d(parent.side * 39, 33, 0); scale: Qt.vector3d(0.16, 0.38, 0.16); tint: "#865950"; eulerRotation.z: parent.side * 15 }
                    Part { position: Qt.vector3d(parent.side * 46, 13, 0); scale: Qt.vector3d(0.17, 0.15, 0.17); tint: "#493743" }
                    Part { position: Qt.vector3d(parent.side * 15, -7, 0); scale: Qt.vector3d(0.24, 0.46, 0.22); tint: root.hasGreaves ? "#8495a0" : "#484353" }
                    Part { position: Qt.vector3d(parent.side * 16, -28, 7); scale: Qt.vector3d(0.25, 0.12, 0.33); tint: root.hasBoots ? "#ac8055" : "#3b2d35" }
                }
            }
            Node {
                visible: root.hasWeapon
                position: Qt.vector3d(48, 10, 9)
                eulerRotation.z: -24
                Part { position.y: 30; scale: Qt.vector3d(0.10, 0.60, 0.04); tint: root.weaponColor; metal: 0.50 }
                Part { source: "#Cone"; position.y: 58; scale: Qt.vector3d(0.10, 0.12, 0.05); tint: root.weaponColor; metal: 0.50 }
                Part { position: Qt.vector3d(0, 29, 2.4); scale: Qt.vector3d(0.026, 0.50, 0.02); tint: "#655460" }
                Part { position.y: 2; scale: Qt.vector3d(0.27, 0.05, 0.09); tint: "#c1935b" }
                Part { position.y: -9; scale: Qt.vector3d(0.07, 0.22, 0.06); tint: "#5e3b32" }
            }
            Node {
                visible: root.hasShield
                position: Qt.vector3d(-42, 29, 19)
                Part { source: "#Cylinder"; scale: Qt.vector3d(0.42, 0.052, 0.50); eulerRotation.x: 90; tint: root.shieldColor }
                Part { source: "#Cylinder"; position.z: 4; scale: Qt.vector3d(0.30, 0.05, 0.37); eulerRotation.x: 90; tint: "#6d8495" }
                Part { source: "#Sphere"; position.z: 8; scale: Qt.vector3d(0.14, 0.14, 0.08); tint: "#dcc293" }
            }
            Part { visible: root.hasAccessory; source: "#Sphere"; position: Qt.vector3d(10, 76, 15); scale: Qt.vector3d(.12, .12, .10); tint: "#e4854d" }
        }

        Node {
            visible: root.mode === "item"
            position.y: 43
            eulerRotation: Qt.vector3d(root.pitch, root.yaw, 0)
            Node {
                visible: root.itemKind === "sword"
                eulerRotation.z: -28
                Part { position.y: 12; scale: Qt.vector3d(.16, .83, .065); tint: root.itemColor; metal: .4 }
                Part { source: "#Cone"; position.y: 52; scale: Qt.vector3d(.16, .19, .08); tint: root.itemColor; metal: .4 }
                Part { position: Qt.vector3d(0, 12, 3.5); scale: Qt.vector3d(.045, .69, .025); tint: "#786878"; metal: .2 }
                Part { position: Qt.vector3d(-7.5, 13, 1); scale: Qt.vector3d(.025, .80, .018); tint: "#d4bdaf"; metal: .4 }
                Part { position.y: -61; source: "#Sphere"; scale: Qt.vector3d(.14, .13, .10); tint: "#c08a5c" }
                Part { position.y: -27; scale: Qt.vector3d(.37, .07, .13); tint: "#d9a065" }
                Part { position.y: -45; scale: Qt.vector3d(.085, .33, .08); tint: "#704237" }
            }
            Node {
                visible: root.itemKind === "shield" || root.itemKind === "armor"
                Part { source: "#Cylinder"; scale: Qt.vector3d(.92, .09, 1.08); eulerRotation.x: 90; tint: "#d6a468" }
                Part { source: "#Cylinder"; position.z: 7; scale: Qt.vector3d(.77, .07, .92); eulerRotation.x: 90; tint: root.itemColor }
                Part { source: "#Sphere"; position.z: 13; scale: Qt.vector3d(.24, .24, .14); tint: "#e4c9a1" }
            }
            Node {
                visible: root.itemKind === "ring"
                Repeater3D {
                    model: 16
                    delegate: Part {
                        required property int index
                        source: "#Sphere"
                        position: Qt.vector3d(Math.cos(index * Math.PI / 8) * 28, Math.sin(index * Math.PI / 8) * 28, 0)
                        scale: Qt.vector3d(.17, .17, .17)
                        tint: "#c88c4d"
                    }
                }
                Part { position.y: 33; eulerRotation.z: 45; scale: Qt.vector3d(.21, .21, .21); tint: root.itemColor }
            }
            Node {
                visible: root.itemKind === "potion"
                Part { source: "#Sphere"; position.y: -13; scale: Qt.vector3d(.59, .65, .44); tint: "#b35464"; metal: .2 }
                Part { source: "#Cylinder"; position.y: 20; scale: Qt.vector3d(.20, .35, .20); tint: root.itemColor }
                Part { source: "#Cylinder"; position.y: 39; scale: Qt.vector3d(.24, .12, .24); tint: "#bb8156" }
            }
            Node {
                visible: root.itemKind === "helmet" || root.itemKind === "boots" || root.itemKind === "greaves"
                Part { source: "#Sphere"; scale: Qt.vector3d(.69, .62, .61); tint: root.itemColor }
                Part { position: Qt.vector3d(0, -10, 23); scale: Qt.vector3d(.56, .22, .24); tint: "#423842" }
                Part { position.y: 4; scale: Qt.vector3d(.69, .075, .48); tint: "#bb8156" }
            }
            Node {
                visible: ["sword", "shield", "armor", "ring", "potion", "helmet", "boots", "greaves"].indexOf(root.itemKind) < 0
                Part { eulerRotation: Qt.vector3d(28, 33, 22); scale: Qt.vector3d(.49, .57, .43); tint: root.itemColor }
                Part { eulerRotation: Qt.vector3d(18, -24, 11); position: Qt.vector3d(23, -13, 8); scale: Qt.vector3d(.40, .34, .45); tint: "#816375" }
            }
        }

        Node {
            visible: root.mode === "forge"
            eulerRotation.y: root.yaw
            Part { position.y: -24; scale: Qt.vector3d(1.20, 0.25, .69); tint: "#49303a" }
            Part { position.y: 3; scale: Qt.vector3d(.54, .48, .47); tint: "#504754" }
            Part { position.y: 31; scale: Qt.vector3d(1.35, 0.20, .49); tint: "#7c7989" }
            Part { position: Qt.vector3d(70, 28, 0); source: "#Cone"; eulerRotation.z: -90; scale: Qt.vector3d(.39, .70, .35); tint: "#7c7989" }
            Part { position: Qt.vector3d(-10, 46, 0); scale: Qt.vector3d(.38, .10, .24); tint: "#f78b51"; emission: "#922703" }
            Repeater3D {
                model: 20
                delegate: Part {
                    required property int index
                    property real angle: index * 2.4
                    visible: root.sparking
                    source: "#Sphere"
                    tint: "#ffd077"
                    emission: "#ec661b"
                    position: Qt.vector3d(-10 + Math.cos(angle) * (50 + index) * root.sparkPhase,
                                            47 + (110 + index * 3) * root.sparkPhase - 113 * root.sparkPhase * root.sparkPhase,
                                            Math.sin(angle) * 73 * root.sparkPhase)
                    scale: Qt.vector3d(.025 + index % 3 * .009, .044, .025)
                }
            }
        }
    }

    SequentialAnimation {
        id: sparks
        PropertyAction { target: root; property: "sparking"; value: true }
        NumberAnimation { target: root; property: "sparkPhase"; from: 0; to: 1; duration: 740 }
        PropertyAction { target: root; property: "sparking"; value: false }
    }
    MouseArea {
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: pressed ? Qt.ClosedHandCursor : Qt.OpenHandCursor
        property real previousX
        property real previousY
        onPressed: function(mouse) { previousX = mouse.x; previousY = mouse.y }
        onPositionChanged: function(mouse) {
            if (pressed) {
                root.yaw += (mouse.x - previousX) * .55
                root.pitch = Math.max(-24, Math.min(24, root.pitch + (mouse.y - previousY) * .30))
                previousX = mouse.x
                previousY = mouse.y
            }
        }
    }
}
