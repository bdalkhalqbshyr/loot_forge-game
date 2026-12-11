import QtQuick
import QtQuick3D
import LootForge 1.0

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
    property var heroParts: []
    property var worn: ({})
    property var heroColors: ({})
    property bool reducedMotion: false
    property real yaw: -19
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
            position: root.mode === "hero" ? Qt.vector3d(0, 92, 305) : Qt.vector3d(0, 83, 290)
            eulerRotation.x: root.mode === "hero" ? -8 : -10
            fieldOfView: root.mode === "hero" ? 40 : 46
        }
        DirectionalLight {
            eulerRotation: Qt.vector3d(-32, -38, 6)
            color: root.mode === "hero" ? "#f4decc" : "#ffdab1"
            ambientColor: root.mode === "hero" ? "#a99aab" : "#675568"
            brightness: root.mode === "hero" ? 1.55 : 1.6
            castsShadow: root.mode === "hero"
            shadowFactor: 23
        }
        DirectionalLight { eulerRotation: Qt.vector3d(20, 142, 0); color: "#a172a5"; brightness: 0.9 }
        PointLight { position: Qt.vector3d(85, 85, -55); color: "#f77737"; brightness: 3.2 }

        Part { source: "#Cylinder"; tint: "#332832"; position.y: -45; scale: Qt.vector3d(3.4, 0.12, 3.4) }
        Part { source: "#Cylinder"; tint: "#a46a4e"; position.y: -39; scale: Qt.vector3d(1.75, 0.06, 1.75) }
        Part { source: "#Cylinder"; tint: "#40303a"; position.y: -35; scale: Qt.vector3d(1.65, 0.07, 1.65) }

        Node {
            visible: root.mode === "hero"
            Part { position: Qt.vector3d(-96, 46, -64); scale: Qt.vector3d(.15, 1.75, .34); tint: "#332832" }
            Part { position: Qt.vector3d(96, 46, -64); scale: Qt.vector3d(.15, 1.75, .34); tint: "#332832" }
            Repeater3D {
                model: 15
                delegate: Part {
                    required property int index
                    property real angle: Math.PI * index / 14
                    position: Qt.vector3d(Math.cos(angle) * 96, 122 + Math.sin(angle) * 67, -64)
                    eulerRotation.z: index * 180 / 14
                    scale: Qt.vector3d(.13, .24, .29)
                    tint: index % 2 ? "#4e3942" : "#49333e"
                }
            }
            Part { position: Qt.vector3d(-94, 12, -62); tint: "#875646"; scale: Qt.vector3d(.25, .035, .33) }
            Part { position: Qt.vector3d(94, 12, -62); tint: "#875646"; scale: Qt.vector3d(.25, .035, .33) }
            Part { position: Qt.vector3d(-91, 20, -54); source: "#Sphere"; tint: "#e3a470"; emission: "#532308"; scale: Qt.vector3d(.06, .14, .07) }
            Part { position: Qt.vector3d(91, 20, -54); source: "#Sphere"; tint: "#e3a470"; emission: "#532308"; scale: Qt.vector3d(.06, .14, .07) }
        }

        Node {
            visible: root.mode === "hero"
            eulerRotation: Qt.vector3d(root.pitch, root.yaw, 0)
            Repeater3D {
                model: root.heroParts
                delegate: Model {
                    id: layer
                    required property var modelData
                    visible: !modelData.slot || (Boolean(root.worn[modelData.slot]) !== modelData.absent)
                    geometry: RowanMesh { meshName: layer.modelData.mesh }
                    materials: PrincipledMaterial {
                        baseColor: root.heroColors[layer.modelData.variant] || layer.modelData.color
                        metalness: layer.modelData.metal
                        roughness: .70 - layer.modelData.metal * .42
                    }
                }
            }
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
