import Foundation
import GameKit
import SwiftUI

@MainActor
extension UIApplication {
    static var topViewController: UIViewController? {
        let scenes = shared.connectedScenes.compactMap { $0 as? UIWindowScene }
        let window = scenes.first(where: { $0.activationState == .foregroundActive })?.windows.first(where: { $0.isKeyWindow })
            ?? scenes.first?.windows.first(where: { $0.isKeyWindow })
            ?? scenes.first?.windows.first
        var top = window?.rootViewController
        while let presented = top?.presentedViewController {
            top = presented
        }
        return top
    }
}

@MainActor
final class GameCenterManager: NSObject, ObservableObject {
    @Published private(set) var isAuthenticated = false
    @Published private(set) var localPlayerAlias = String(localized: "No autenticado", bundle: .game)
    @Published private(set) var isInMatch = false
    @Published private(set) var connectedPlayerNames: [String] = []
    @Published var lastError: String?
    @Published var showsMatchmakerSheet = false
    @Published var achievements: [GameAchievement] = GameCenterManager.defaultAchievements

    private(set) var activeMatch: GKMatch?

    var onPacketReceived: ((LocalMatchPacket) -> Void)?
    var onMatchStarted: (() -> Void)?
    var onAchievementUnlocked: ((GameAchievement) -> Void)?

    static let defaultAchievements: [GameAchievement] = [
        GameAchievement(
            id: "achievement_mirror_kill",
            title: String(localized: "Reflejo Mortal", bundle: .game),
            description: String(localized: "Elimina a un enemigo devolviéndole su propio rayo con el Escudo Espejo.", bundle: .game),
            icon: "shield.righthalf.filled",
            points: 15
        ),
        GameAchievement(
            id: "achievement_coop_revive",
            title: String(localized: "Paramédico de Combate", bundle: .game),
            description: String(localized: "Revive a un compañero caído inflando su plasta con la Bomba de Aire.", bundle: .game),
            icon: "wind",
            points: 20
        ),
        GameAchievement(
            id: "achievement_water_slide",
            title: String(localized: "Acrobacia Acuática", bundle: .game),
            description: String(localized: "Lánzate a toda velocidad por el gran tobogán de 5.6m y cae de lleno a la piscina.", bundle: .game),
            icon: "figure.pool.swim",
            points: 10
        ),
        GameAchievement(
            id: "achievement_mirror_world",
            title: String(localized: "Al Otro Lado del Espejo", bundle: .game),
            description: String(localized: "Alcanza 3,000 puntos y cruza el portal líquido hacia el Gran Salón Arcoíris.", bundle: .game),
            icon: "sparkles",
            points: 25
        ),
        GameAchievement(
            id: "achievement_colossus_defeat",
            title: String(localized: "Cazador de Sombras", bundle: .game),
            description: String(localized: "Sobrevive a las oleadas y destruye al Gólem Colosal de Vantablack.", bundle: .game),
            icon: "crown.fill",
            points: 30
        ),
        GameAchievement(
            id: "achievement_deep_dive",
            title: String(localized: "Explorador Abisal", bundle: .game),
            description: String(localized: "Bucea en la fosa profunda de la piscina (-11 m) y alcanza el reino sumergido.", bundle: .game),
            icon: "arrow.down.to.line.compact",
            points: 15
        ),
        GameAchievement(
            id: "achievement_efficient_battery",
            title: String(localized: "Batería Eficiente", bundle: .game),
            description: String(localized: "Consigue una racha de 3 bajas con el láser antes de que la batería se agote.", bundle: .game),
            icon: "bolt.batteryblock.fill",
            points: 20
        ),
        GameAchievement(
            id: "achievement_lumina_rescued",
            title: String(localized: "Salvador de Lumina", bundle: .game),
            description: String(localized: "Supera la Oleada 15, rescata a Lumina y completa la campaña al 100%.", bundle: .game),
            icon: "crown.fill",
            points: 100
        ),
        GameAchievement(
            id: "achievement_quantum_puzzle",
            title: String(localized: "Maestro de la Refracción", bundle: .game),
            description: String(localized: "Alinea un haz continuo de fotones entre espejos para activar el receptor del Chrono-Core.", bundle: .game),
            icon: "clock.arrow.circlepath",
            points: 35
        ),
        GameAchievement(
            id: "achievement_drone_deflection",
            title: String(localized: "Desvío Estratosférico", bundle: .game),
            description: String(localized: "Inclina el Escudo Espejo hacia el cielo y pulveriza a un Drone Centinela con su propio láser aéreo.", bundle: .game),
            icon: "airplane.departure",
            points: 25
        ),
        GameAchievement(
            id: "achievement_photonic_overcharge",
            title: String(localized: "Saturación Fotónica Suprema", bundle: .game),
            description: String(localized: "Mantén activas las 4 luminarias del santuario al 100% durante una oleada avanzada (Oleada 10+).", bundle: .game),
            icon: "lightbulb.max.fill",
            points: 30
        )
    ]

    override init() {
        super.init()
        loadAchievements()
        configureAccessPoint()
        authenticateLocalPlayer()
    }

    func loadAchievements() {
        if let data = UserDefaults.standard.data(forKey: "saved_achievements"),
           let saved = try? JSONDecoder().decode([GameAchievement].self, from: data) {
            var merged = Self.defaultAchievements
            for i in merged.indices {
                if let found = saved.first(where: { $0.id == merged[i].id }), found.isUnlocked {
                    merged[i].isUnlocked = true
                    merged[i].unlockedDate = found.unlockedDate
                }
            }
            achievements = merged
        }
    }

    func saveAchievements() {
        if let data = try? JSONEncoder().encode(achievements) {
            UserDefaults.standard.set(data, forKey: "saved_achievements")
        }
    }

    func unlockAchievement(_ id: String) {
        guard let index = achievements.firstIndex(where: { $0.id == id }), !achievements[index].isUnlocked else { return }
        achievements[index].isUnlocked = true
        achievements[index].unlockedDate = Date()
        saveAchievements()
        let unlockedItem = achievements[index]
        onAchievementUnlocked?(unlockedItem)

        if GKLocalPlayer.local.isAuthenticated {
            let gk = GKAchievement(identifier: id)
            gk.percentComplete = 100.0
            gk.showsCompletionBanner = true
            GKAchievement.report([gk]) { _ in }
        }
    }

    func reportProgress(id: String, percent: Double) {
        let clamped = min(100.0, max(0.0, percent))
        if GKLocalPlayer.local.isAuthenticated {
            let gk = GKAchievement(identifier: id)
            gk.percentComplete = clamped
            gk.showsCompletionBanner = (clamped >= 100.0)
            GKAchievement.report([gk]) { _ in }
        }
        if clamped >= 100.0 {
            unlockAchievement(id)
        }
    }

    func configureAccessPoint() {
        GKAccessPoint.shared.location = .topLeading
        GKAccessPoint.shared.showHighlights = false
        GKAccessPoint.shared.isActive = false
    }

    func triggerGameCenterLogin() {
        configureAccessPoint()
        let localPlayer = GKLocalPlayer.local
        if localPlayer.isAuthenticated {
            self.isAuthenticated = true
            self.localPlayerAlias = localPlayer.alias
            GKAccessPoint.shared.trigger(state: .localPlayerProfile, handler: {})
        } else {
            authenticateLocalPlayer()
            GKAccessPoint.shared.trigger(state: .dashboard, handler: {})
        }
    }

    func authenticateLocalPlayer() {
        let localPlayer = GKLocalPlayer.local
        if localPlayer.isAuthenticated {
            self.isAuthenticated = true
            self.localPlayerAlias = localPlayer.alias
            self.lastError = nil
            GKAccessPoint.shared.isActive = false
            return
        }
        localPlayer.authenticateHandler = { [weak self] vc, error in
            Task { @MainActor [weak self] in
                guard let self else { return }
                if let vc {
                    // Present Apple's native Game Center Sign-In banner/dialog on top-most view controller
                    if let topVC = UIApplication.topViewController {
                        topVC.present(vc, animated: true)
                    }
                } else if localPlayer.isAuthenticated {
                    self.isAuthenticated = true
                    self.localPlayerAlias = localPlayer.alias
                    self.lastError = nil
                    GKAccessPoint.shared.isActive = false
                } else {
                    self.isAuthenticated = false
                    if let error {
                        self.lastError = error.localizedDescription
                    } else {
                        self.lastError = String(localized: "Para jugar por Internet, activa Game Center en los Ajustes de tu iPhone/iPad.", bundle: .game)
                    }
                }
            }
        }
    }

    private var activeCoordinator: GameCenterMatchmakerCoordinator?

    func presentMatchmaker(maxPlayers: Int = 8) {
        let localPlayer = GKLocalPlayer.local
        guard localPlayer.isAuthenticated else {
            self.isAuthenticated = false
            self.lastError = String(localized: "Debes iniciar sesión en Game Center (Ajustes de iOS -> Game Center).", bundle: .game)
            triggerGameCenterLogin()
            return
        }

        let clampedMax = max(2, min(16, maxPlayers))
        let request = GKMatchRequest()
        request.minPlayers = 2
        request.maxPlayers = clampedMax
        request.defaultNumberOfPlayers = clampedMax
        request.inviteMessage = String(localized: "¡Únete a mi escuadrón en Lumi: Laser Tracer (hasta \(clampedMax) jugadores)!", bundle: .game)

        guard let vc = GKMatchmakerViewController(matchRequest: request) else { return }
        let coordinator = GameCenterMatchmakerCoordinator(gameCenter: self)
        vc.matchmakerDelegate = coordinator
        self.activeCoordinator = coordinator

        if let topVC = UIApplication.topViewController {
            topVC.present(vc, animated: true)
        }
    }

    func startMatchNowWithConnectedPlayers() {
        guard let activeMatch, !activeMatch.players.isEmpty else { return }
        GKMatchmaker.shared().finishMatchmaking(for: activeMatch)
        onMatchStarted?()
    }

    func startMatch(_ match: GKMatch) {
        self.activeMatch = match
        self.isInMatch = true
        let names = match.players.map { $0.displayName.isEmpty ? $0.alias : $0.displayName }
        self.connectedPlayerNames = names.isEmpty ? [String(localized: "Jugador Online", bundle: .game)] : names
        self.showsMatchmakerSheet = false
        match.delegate = self

        let hello = LocalMatchPacket(
            kind: .hello,
            peerID: GKLocalPlayer.local.alias,
            timestamp: Date().timeIntervalSince1970
        )
        sendPacket(hello)

        if match.expectedPlayerCount == 0 {
            onMatchStarted?()
        }
    }

    func leaveMatch() {
        activeMatch?.disconnect()
        activeMatch = nil
        isInMatch = false
        connectedPlayerNames = []
    }

    func sendPacket(_ packet: LocalMatchPacket) {
        guard let activeMatch, isInMatch,
              let data = try? JSONEncoder().encode(packet) else { return }
        let mode: GKMatch.SendDataMode = (packet.kind == .state || packet.kind == .controllerInput || packet.kind == .enemySync) ? .unreliable : .reliable
        do {
            try activeMatch.sendData(toAllPlayers: data, with: mode)
        } catch {
            lastError = error.localizedDescription
        }
    }
}

extension GameCenterManager: GKMatchDelegate {
    nonisolated func match(_ match: GKMatch, didReceive data: Data, fromRemotePlayer player: GKPlayer) {
        guard let packet = try? JSONDecoder().decode(LocalMatchPacket.self, from: data) else { return }
        Task { @MainActor in
            self.onPacketReceived?(packet)
        }
    }

    nonisolated func match(_ match: GKMatch, player: GKPlayer, didChange state: GKPlayerConnectionState) {
        Task { @MainActor in
            let names = match.players.map { $0.displayName.isEmpty ? $0.alias : $0.displayName }
            self.connectedPlayerNames = names.isEmpty ? [player.alias] : names
            if state == .connected {
                self.isInMatch = true
                let hello = LocalMatchPacket(
                    kind: .hello,
                    peerID: GKLocalPlayer.local.alias,
                    timestamp: Date().timeIntervalSince1970
                )
                self.sendPacket(hello)
                if match.expectedPlayerCount == 0 {
                    self.onMatchStarted?()
                }
            } else if state == .disconnected && match.players.isEmpty {
                self.isInMatch = false
            }
        }
    }

    nonisolated func match(_ match: GKMatch, didFailWithError error: Error?) {
        Task { @MainActor in
            self.lastError = error?.localizedDescription
            self.isInMatch = false
        }
    }
}

final class GameCenterMatchmakerCoordinator: NSObject, GKMatchmakerViewControllerDelegate {
    unowned let gameCenter: GameCenterManager

    init(gameCenter: GameCenterManager) {
        self.gameCenter = gameCenter
    }

    func matchmakerViewControllerWasCancelled(_ viewController: GKMatchmakerViewController) {
        viewController.dismiss(animated: true)
    }

    func matchmakerViewController(_ viewController: GKMatchmakerViewController, didFailWithError error: Error) {
        viewController.dismiss(animated: true)
        Task { @MainActor in
            self.gameCenter.lastError = error.localizedDescription
        }
    }

    func matchmakerViewController(_ viewController: GKMatchmakerViewController, didFind match: GKMatch) {
        viewController.dismiss(animated: true)
        Task { @MainActor in
            self.gameCenter.startMatch(match)
        }
    }
}

struct GameAchievement: Identifiable, Codable, Equatable {
    let id: String
    let title: String
    let description: String
    let icon: String
    let points: Int
    var isUnlocked: Bool = false
    var unlockedDate: Date? = nil
}


