# Original gameplay logic recovery — stage 6
## Cannon coroutine, projectile lifecycle, collision and impact routing

Target: original *The Pirate: Caribbean Hunt* 10.3.1 ARM64 IL2CPP build.
Source of evidence: original `libil2cpp.so`, original `global-metadata.dat`, Il2CppDumper-Pro method metadata and ARM64 disassembly. RVAs refer to the original native image.

## 1. Cannon.Fire is an iterator, not an immediate projectile call

The public method `Cannon.Fire(float angle, bool ammoDouble, eParty party, float shootOffset)` at RVA `0x1785FF0` creates the compiler-generated iterator `Cannon.<Fire>d__28`. The actual work is in `MoveNext()` at RVA `0x1786714`.

Iterator fields recovered from metadata:
- `<>4__this`: Cannon reference, offset `0x20`
- `ammoDouble`: offset `0x28`
- `angle`: offset `0x2C`
- `party`: offset `0x30`
- `shootOffset`: offset `0x34`
- `<ball>5__2`: spawned GameObject, offset `0x38`

The state machine has a delayed continuation: it creates a `WaitForSeconds` from the Cannon delay field and yields before the projectile setup. On continuation it checks cannon validity/enabled state, toggles the static `Cannon.even` flag, chooses one of the configured shot prefab references and instantiates the selected object. The method then applies a randomized rotation adjustment and position/rotation derived from the cannon transform, names the spawned object, parents it under the cannon transform, and schedules its destruction after 11 seconds.

The prefab-selection branch consults the cannon's serialized prefab fields (`shoot`, `shootDistant`, `shootLow`, `shootLow2`), `lowResShoot`, `inWall`, and the ship's position/transform. The exact semantic mapping of every branch to distance/quality/obstruction is not assigned beyond what the field names and comparisons support. The important confirmed point is that the projectile/effect GameObject is instantiated by the Cannon iterator after a delay; it is not spawned directly by `CannonBattery.Fire`.

## 2. Cannon state and ammunition

Original `Cannon` fields:
| Offset | Field |
|---|---|
| `0x20` | `pos` |
| `0x28` | `shoot` |
| `0x30` | `shootDistant` |
| `0x38` | `shootLow` |
| `0x40` | `shootLow2` |
| `0x48` | `addAngle` |
| `0x4C` | `lowResShoot` |
| `0x50` | `cannonFly` |
| `0x58` | `inWall` |
| `0x60` | `ship` |
| `0x68` | `ammoPrefab` |
| `0x70` | `myZ` |
| `0x74` | `damageMul` |
| `0x78` | `delay` |
| `0x80` | `closeMesh` |
| `0x88` | `openMesh` |
| `0x90` | `exist` |

`Cannon.HasAmmo()` checks the loaded ammo prefab reference (Unity object validity), so battery firing eligibility ultimately depends on each cannon having a loaded projectile prefab. `LoadAmmo` and `Unload` manage that per-cannon reference. The cannon coroutine also checks its existence/enabled state before creating the projectile.

## 3. CannonBall lifecycle

Original `CannonBall` fields:
- `type` (`hpType`) at `0x20`
- `damage` float at `0x24`
- `waterExpl`, `expl`, `sailExpl` GameObjects at `0x28`, `0x30`, `0x38`
- `rot` at `0x40`
- `party` at `0x44`
- `exit` at `0x48`

Methods and addresses:
- `Awake`: `0x1786DA8`
- `Start`: `0x1786E20`
- `Update`: `0x1786FBC`
- `BumWater`: `0x178707C`
- `Bum`: `0x177F620`
- `BumSail`: `0x17871AC`
- `OnTriggerEnter(Collider)`: `0x17872E0`

The update loop reads the projectile transform position and checks its vertical/world-space condition. If the projectile reaches the water condition, it calls `BumWater()`. It also advances its rotation using `Time.deltaTime`. The projectile is therefore an active runtime object with a per-frame update, not merely a one-shot visual.

## 4. Collision-to-ship damage path

`CannonBall.OnTriggerEnter(Collider other)` at RVA `0x17872E0`:
1. Obtains the collider's GameObject.
2. Resolves a `Ship_Collision` component from that object.
3. Checks that the component is not null.
4. Calls `Ship_Collision.CanHit(projectile.party)`.
5. If the party check accepts the hit, obtains the projectile transform position and calls:
   `Ship_Collision.Hit(damage, type, party)`.

Resolved target methods:
- `Ship_Collision.CanHit(int party)`: RVA `0x181D604`
- `Ship_Collision.Hit(float damage, hpType hitType, eParty byParty)`: RVA `0x181D624`

This is the confirmed bridge between a cannonball collision and ship damage. The projectile does not directly call `Ship.HitHull`/ `HitSail`/ `HitCrew`; it routes through the collision component, which owns the acceptance and damage-dispatch boundary.

## 5. Impact effects

The three impact handlers instantiate their configured effect prefabs at the projectile transform position and schedule cleanup:
- `BumWater()`: uses `waterExpl`
- `Bum()`: uses `expl`
- `BumSail()`: uses `sailExpl`

Each handler also deactivates/destroys or otherwise terminates the projectile GameObject through the Unity object lifecycle. Exact effect duration and all exit guards remain to be fully transcribed from each method's disassembly.

## 6. Mortar projectile is a separate implementation

`CannonBall_Mortar` is a separate component, not simply `CannonBall` with a different prefab. Its metadata adds:
- `SphereCollider sc` at `0x40`
- `Rigidbody rb` at `0x50`
- `party` at `0x4C`
- `exit` at `0x58`

Its methods have distinct native implementations:
- `Start`: `0x1787F8C`
- `Update`: `0x17880C4`
- `BumWater`: `0x1788148`
- `Bum`: `0x1788278`
- `BumSail`: `0x17883AC`
- `OnTriggerEnter`: `0x17884E0`

The mortar projectile owns a Rigidbody and SphereCollider, so its motion/collision path is physically distinct from the ordinary cannonball. Its trigger handler resolves `Ship_Collision` and uses the same general party-gated ship-hit interface, but its full body contains additional collider/rigidbody-specific handling and still needs a separate line-by-line reconstruction.

## 7. Mortar launch path

`Mortar.Fire()` at RVA `0x192F684`:
- checks the mortar cooldown using `Time.time` and `timeShot`;
- validates the loaded mortar ammo prefab;
- obtains the mortar mount position and ship transform;
- instantiates the mortar projectile/effect object at the mount position;
- applies world/local Euler-angle adjustments to the spawned object's transform;
- parents the spawned object under the relevant transform and schedules cleanup for temporary launch effects;
- returns a boolean success result.

The ship-level `Ship.FireMortar()` then handles cargo consumption and multiplayer notification. `Mortar.NetFire()` is a separate remote/network entry point.

## 8. Confirmed end-to-end path

Ordinary cannon shot:
```text
ShipControl / ShipAI
  -> Ship.Fire(direction)
  -> CannonBattery.Fire()
  -> Cannon.Fire(angle, ammoDouble, party, shootOffset)
  -> Cannon.<Fire>d__28.MoveNext()
  -> instantiate projectile GameObject
  -> CannonBall.Update()
  -> CannonBall.OnTriggerEnter()
  -> Ship_Collision.CanHit(party)
  -> Ship_Collision.Hit(damage, hpType, party)
  -> ship damage dispatch (to be reconstructed in the next stage)
```

Mortar shot:
```text
Ship.FireMortar()
  -> Mortar.Fire()
  -> instantiate mortar projectile
  -> CannonBall_Mortar.Update()/OnTriggerEnter()
  -> Ship_Collision.CanHit(party)
  -> Ship_Collision.Hit(...)
```

## 9. Evidence files generated for this stage

- `Cannon_Fire_MoveNext_1786714.full.asm`
- `Cannon__Fire_1785ff0.full.asm`
- `CannonBall__Awake_1786da8.full.asm`
- `CannonBall__Start_1786e20.full.asm`
- `CannonBall__Update_1786fbc.full.asm`
- `CannonBall__BumWater_178707c.full.asm`
- `CannonBall__Bum_177f620.full.asm`
- `CannonBall__BumSail_17871ac.full.asm`
- `CannonBall__OnTriggerEnter_17872e0.full.asm`
- `CannonBall_Mortar__OnTriggerEnter_17884e0.full.asm`
- `Mortar__Fire_192f684.full.asm`

## Remaining work

- Reconstruct `Ship_Collision.CanHit` and `Ship_Collision.Hit` completely.
- Follow the collision component into `Ship.Hit`, hull/sail/crew/battery damage and all modifiers.
- Reconstruct exact projectile damage setup in `CannonBall.Start` and mortar projectile damage setup.
- Determine ballistic motion and collision filters, including the exact conditions that produce water, hull and sail impacts.
- Resolve all enum values for `hpType` and party values from metadata and call sites.

This stage establishes the projectile-to-ship collision route. It does not claim the entire damage/ballistics subsystem is complete.
