import QtQuick
import QtQuick3D

Item {
    id: root
    property vector3d player: Qt.vector3d(50, 657, 550)
    property real heading: 0
    property real pitch: -5.7
    property vector3d target: Qt.vector3d(0, 0, 0)
    property bool showTarget: false
    property real swing: 0
    property bool guard: false
    property bool carrying: true
    property color bladeColor: "#a77e58"

    component Prop: Model {
        id: part
        property color tint: "#a18464"
        property bool glow: false
        source: "#Cube"
        materials: PrincipledMaterial {
            baseColor: part.tint
            roughness: .66
            lighting: part.glow ? PrincipledMaterial.NoLighting : PrincipledMaterial.FragmentLighting
        }
    }

    View3D {
        anchors.fill: parent
        camera: eyes
        environment: SceneEnvironment {
            clearColor: "#9ac9d0"
            backgroundMode: SceneEnvironment.Color
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.High
            fog: Fog {
                enabled: true
                color: "#9ac9d0"
                density: 1
                depthEnabled: true
                depthNear: 1300
                depthFar: 2700
            }
        }
        PerspectiveCamera {
            id: eyes
            position: root.player
            eulerRotation: Qt.vector3d(root.pitch, -root.heading, 0)
            fieldOfView: 69
            clipNear: 6
            clipFar: 7200
            Node {
                position: root.guard ? Qt.vector3d(23, -29, -72) : Qt.vector3d(47, -45, -77)
                scale: Qt.vector3d(.83, .83, .83)
                eulerRotation: Qt.vector3d(-20 - root.swing * 115, -17, 19 - root.swing * 126)
                Prop { position.y: 0; scale: Qt.vector3d(.12, .27, .14); tint: "#705047" }
                Prop { visible: root.carrying; position.y: 13; scale: Qt.vector3d(.28, .035, .08); tint: "#be8e58" }
                Prop { visible: root.carrying; position.y: 42; scale: Qt.vector3d(.078, .54, .034); tint: root.bladeColor }
                Prop { visible: root.carrying; source: "#Cone"; position.y: 68; scale: Qt.vector3d(.077, .12, .034); tint: root.bladeColor }
            }
        }
        DirectionalLight { eulerRotation: Qt.vector3d(-37, -38, 0); brightness: 1.65; color: "#ffe2b5"; ambientColor: "#aa9e8c" }
        DirectionalLight { eulerRotation: Qt.vector3d(19, 150, 0); brightness: .43; color: "#bcecf7" }

        Repeater3D {
            model: voxelChunks
            delegate: Model {
                required property var meshData
                geometry: meshData
                materials: PrincipledMaterial {
                    baseColor: "white"
                    lighting: PrincipledMaterial.NoLighting
                    vertexColorsEnabled: true
                    cullMode: Material.NoCulling
                }
            }
        }

        Node {
            position: Qt.vector3d(Math.floor(root.player.x / 2400) * 2400, 1550, Math.floor(root.player.z / 2400) * 2400)
            Repeater3D {
                model: 10
                delegate: Prop {
                    required property int index
                    glow: true
                    tint: index % 2 ? "#c3dde0" : "#cee5e5"
                    position: Qt.vector3d(Math.sin(index * 42) * 3800, index % 3 * 95, Math.cos(index * 13) * 3950)
                    scale: Qt.vector3d(4 + index % 4 * 1.65, .25 + index % 2 * .22, 1.4 + index % 4)
                }
            }
        }

        Model {
            source: "#Cube"
            position: root.target
            visible: root.showTarget
            scale: Qt.vector3d(1.012, 1.012, 1.012)
            materials: PrincipledMaterial {
                baseColor: "#f6dc9a"
                opacity: .13
                alphaMode: PrincipledMaterial.Blend
                lighting: PrincipledMaterial.NoLighting
            }
        }

        Repeater3D {
            model: worldCreatures
            delegate: Node {
                id: beast
                required property var actor
                property bool warden: actor.kind === "warden"
                property bool cinder: actor.kind === "cinder"
                property color hide: actor.stagger ? "#e5a881" : actor.windup ? "#bd6651" :
                                     warden ? "#727d80" : cinder ? "#a35b44" : "#7f9961"
                property color trim: warden ? "#ac9a77" : cinder ? "#b77d4a" : "#a0ae69"
                position: Qt.vector3d(actor.x, actor.y, actor.z)
                eulerRotation: Qt.vector3d(actor.windup ? -12 : actor.stagger ? 12 : 0, actor.yaw, 0)
                scale: warden ? Qt.vector3d(1.12, 1.08, 1.1) : Qt.vector3d(.92, .93, .92)

                Prop { position: Qt.vector3d(0, 62, 0); scale: Qt.vector3d(.57, .54, .36); tint: beast.hide }
                Prop { position: Qt.vector3d(0, 59, 19); scale: Qt.vector3d(.36, .29, .07); tint: beast.trim }
                Prop { position: Qt.vector3d(0, 110, 0); scale: Qt.vector3d(.52, .43, .46); tint: beast.hide }
                Prop { position: Qt.vector3d(0, 134, -2); scale: Qt.vector3d(.58, .10, .48); tint: beast.trim }
                Prop { position: Qt.vector3d(0, 102, 23); scale: Qt.vector3d(.37, .13, .075); tint: "#374039" }
                Prop { position: Qt.vector3d(0, 108, 25); scale: Qt.vector3d(.12, .09, .064); tint: beast.hide }
                Prop { position: Qt.vector3d(-12, 117, 24); scale: Qt.vector3d(.09, .07, .03); tint: beast.warden ? "#a9eff5" : "#ffdf87"; glow: true }
                Prop { position: Qt.vector3d(12, 117, 24); scale: Qt.vector3d(.09, .07, .03); tint: beast.warden ? "#a9eff5" : "#ffdf87"; glow: true }
                Prop { position: Qt.vector3d(-34, 116, 0); scale: Qt.vector3d(.16, .19, .26); eulerRotation.z: 27; tint: beast.trim }
                Prop { position: Qt.vector3d(34, 116, 0); scale: Qt.vector3d(.16, .19, .26); eulerRotation.z: -27; tint: beast.trim }
                Prop { position: Qt.vector3d(-36, 67, 0); scale: Qt.vector3d(.19, .42, .28); tint: beast.hide }
                Prop { position: Qt.vector3d(36, 67, 0); scale: Qt.vector3d(.19, .42, .28); tint: beast.hide; eulerRotation.x: beast.actor.windup ? -70 : 0 }
                Prop { position: Qt.vector3d(-16, 22, 0); scale: Qt.vector3d(.22, .41, .21); tint: "#55564b" }
                Prop { position: Qt.vector3d(16, 22, 0); scale: Qt.vector3d(.22, .41, .21); tint: "#55564b" }
                Prop { position: Qt.vector3d(-16, 6, 5); scale: Qt.vector3d(.27, .12, .33); tint: "#473a3c" }
                Prop { position: Qt.vector3d(16, 6, 5); scale: Qt.vector3d(.27, .12, .33); tint: "#473a3c" }
                Prop { visible: beast.warden; position: Qt.vector3d(-37, 60, 18); scale: Qt.vector3d(.24, .44, .07); tint: "#a49270" }
            }
        }
    }
}
