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
    property real sway: 0
    property int combo: 0
    property bool sidestep: false
    property var beaconSignals: []
    property bool guard: false
    property bool carrying: true
    property real daylight: 1
    property bool peaceful: false
    property color sky: Qt.rgba(.605 * daylight, .79 * daylight, .815 * daylight + (1 - daylight) * .24, 1)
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
            clearColor: root.sky
            backgroundMode: SceneEnvironment.Color
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.High
            fog: Fog {
                enabled: true
                color: root.sky
                density: 1
                depthEnabled: true
                depthNear: 1300
                depthFar: 2700
            }
        }
        PerspectiveCamera {
            id: eyes
            position: root.player
            eulerRotation: Qt.vector3d(root.pitch, -root.heading, root.sidestep ? 3.2 : 0)
            fieldOfView: root.sidestep ? 72 : 69
            clipNear: 6
            clipFar: 7200
            Node {
                visible: !root.peaceful || root.swing > 0
                position: root.guard ? Qt.vector3d(23, -29, -72) : Qt.vector3d(47 + root.sway * 2, -45 - root.sway * 1.8, -77)
                scale: Qt.vector3d(.83, .83, .83)
                eulerRotation: Qt.vector3d(-20 - root.swing * 115, -17, 19 - root.swing * (root.combo === 3 ? 166 : 126))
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
                    baseColor: Qt.rgba(root.daylight, root.daylight, root.daylight + (1 - root.daylight) * .45, 1)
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
            model: root.beaconSignals
            delegate: Node {
                id: beacon
                required property var modelData
                position: Qt.vector3d(modelData.x, modelData.y, modelData.z)
                Prop { position.y: 10; scale: Qt.vector3d(.77, .22, .77); tint: "#695761" }
                Prop { position.y: 23; scale: Qt.vector3d(.64, .07, .64); tint: "#b48952" }
                Prop { visible: beacon.modelData.lit; source: "#Sphere"; position.y: 35;
                       scale: Qt.vector3d(.36, .34, .36); tint: "#ffd080"; glow: true }
                Prop { visible: beacon.modelData.lit; source: "#Cone"; position.y: 85;
                       scale: Qt.vector3d(.32, 1.25, .32); tint: "#ffc460"; opacity: .64; glow: true }
                Prop { visible: beacon.modelData.lit; source: "#Cylinder"; position.y: 238;
                       scale: Qt.vector3d(.065, 2.82, .065); tint: "#ffe099"; opacity: .55; glow: true }
            }
        }

        Repeater3D {
            model: worldResidents
            delegate: Node {
                id: villager
                required property var person
                property real pace: Math.sin(person.stride) * 18
                position: Qt.vector3d(person.x, person.y, person.z)
                eulerRotation.y: person.yaw
                Prop { position: Qt.vector3d(0, 86, 0); scale: Qt.vector3d(.36, .49, .24); tint: villager.person.coat }
                Prop { position: Qt.vector3d(0, 69, 0); scale: Qt.vector3d(.41, .18, .26); tint: villager.person.coat }
                Prop { position: Qt.vector3d(0, 112, 0); source: "#Cylinder"; scale: Qt.vector3d(.14, .16, .14); tint: villager.person.skin }
                Prop { position: Qt.vector3d(0, 128, 1); source: "#Sphere"; scale: Qt.vector3d(.248, .302, .252); tint: villager.person.skin }
                Prop { position: Qt.vector3d(0, 140, -3); source: "#Sphere"; scale: Qt.vector3d(.256, .22, .263); tint: villager.person.hair }
                Prop { position: Qt.vector3d(0, 124, 13); scale: Qt.vector3d(.09, .022, .014); tint: "#6f443a" }
                Prop { position: Qt.vector3d(0, 130, 13); source: "#Sphere"; scale: Qt.vector3d(.051, .079, .064); tint: villager.person.skin }
                Prop { position: Qt.vector3d(-6, 132, 13); scale: Qt.vector3d(.035, .037, .02); tint: "#34303b" }
                Prop { position: Qt.vector3d(6, 132, 13); scale: Qt.vector3d(.035, .037, .02); tint: "#34303b" }
                Prop { position: Qt.vector3d(0, 72, 1); scale: Qt.vector3d(.39, .075, .264); tint: "#57404a" }
                Prop { position: Qt.vector3d(0, 72, 15); scale: Qt.vector3d(.10, .055, .03); tint: "#d3a66b" }
                Prop { visible: villager.person.key === "iona"; position: Qt.vector3d(0, 84, 13);
                       scale: Qt.vector3d(.235, .31, .041); tint: "#624553" }
                Prop { visible: villager.person.key === "nera" || villager.person.key === "sable";
                       position: Qt.vector3d(0, 140, 1); source: "#Cylinder";
                       scale: Qt.vector3d(.40, .046, .39); tint: villager.person.coat }
                Prop { visible: villager.person.key === "fen"; position: Qt.vector3d(-13, 67, 13);
                       scale: Qt.vector3d(.20, .25, .12); tint: "#d19b62" }
                Prop { visible: villager.person.key === "mara"; position: Qt.vector3d(9, 92, -15);
                       scale: Qt.vector3d(.24, .34, .14); tint: "#9d7555" }
                Repeater3D {
                    model: 2
                    delegate: Node {
                        required property int index
                        property int side: index === 0 ? -1 : 1
                        Node {
                            position: Qt.vector3d(parent.side * 10, 63, 0)
                            eulerRotation.x: parent.side * villager.pace
                            Prop { position.y: -26; scale: Qt.vector3d(.15, .49, .15); tint: "#5b4f61" }
                            Prop { position: Qt.vector3d(0, -53, 5); scale: Qt.vector3d(.17, .17, .25); tint: "#5d4141" }
                        }
                        Node {
                            position: Qt.vector3d(parent.side * 23, 102, 0)
                            eulerRotation: Qt.vector3d(parent.side * -villager.pace, 0, parent.side * 9)
                            Prop { position.y: -16; scale: Qt.vector3d(.13, .35, .15); tint: villager.person.coat }
                            Prop { position.y: -38; source: "#Sphere"; scale: Qt.vector3d(.125, .17, .13); tint: villager.person.skin }
                        }
                    }
                }
            }
        }

        Repeater3D {
            model: worldCreatures
            delegate: Node {
                id: beast
                required property var actor
                property bool bellkeeper: actor.kind === "bellkeeper"
                property bool warden: actor.kind === "warden" || bellkeeper
                property bool cinder: actor.kind === "cinder"
                property color hide: actor.stagger ? "#e5a881" : actor.windup ? "#bd6651" :
                                     bellkeeper ? "#79586a" : warden ? "#727d80" : cinder ? "#a35b44" : "#7f9961"
                property color trim: bellkeeper ? "#bd8b50" : warden ? "#ac9a77" : cinder ? "#b77d4a" : "#a0ae69"
                position: Qt.vector3d(actor.x, actor.y, actor.z)
                eulerRotation: Qt.vector3d(actor.windup ? -12 : actor.stagger ? 12 : 0, actor.yaw, 0)
                scale: bellkeeper ? Qt.vector3d(1.38, 1.22, 1.27) : warden ? Qt.vector3d(1.12, 1.08, 1.1) : Qt.vector3d(.92, .93, .92)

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
                Prop { visible: beast.bellkeeper; source: "#Cone"; position: Qt.vector3d(-19, 144, 5);
                       eulerRotation.z: 23; scale: Qt.vector3d(.20, .23, .19); tint: "#d0a676" }
                Prop { visible: beast.bellkeeper; source: "#Cone"; position: Qt.vector3d(19, 144, 5);
                       eulerRotation.z: -23; scale: Qt.vector3d(.20, .23, .19); tint: "#d0a676" }
                Prop { visible: beast.bellkeeper; position: Qt.vector3d(0, 61, 26);
                       scale: Qt.vector3d(.14, .12, .07); tint: "#ee925d"; glow: true; eulerRotation.z: 45 }
                Prop { visible: beast.warden; position: Qt.vector3d(-37, 60, 18); scale: Qt.vector3d(.24, .44, .07); tint: "#a49270" }
            }
        }
    }
}
