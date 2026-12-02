import SwiftUI
import AVFoundation

/// 🎁 Recompensa permanente de un capítulo de la Crónica de Lumi.
enum ChronicleReward: String, Codable {
    case perfectParry, laserCore, dash, shieldPlus, piercing, cryoMirror, lightPulse, heartPlus, photonFlight

    var icon: String {
        switch self {
        case .perfectParry: return "shield.lefthalf.filled.badge.checkmark"
        case .laserCore: return "bolt.fill"
        case .dash: return "wind"
        case .shieldPlus: return "shield.fill"
        case .piercing: return "arrow.right.to.line.compact"
        case .cryoMirror: return "snowflake"
        case .lightPulse: return "sun.max.trianglebadge.exclamationmark.fill"
        case .heartPlus: return "heart.fill"
        case .photonFlight: return "sparkles"
        }
    }

    var name: String {
        switch self {
        case .perfectParry: return String(localized: "Bloqueo Perfecto", bundle: .game)
        case .laserCore: return String(localized: "Núcleo Láser (+15% daño)", bundle: .game)
        case .dash: return String(localized: "Esquive Rápido", bundle: .game)
        case .shieldPlus: return String(localized: "Escudo Reforzado (+25)", bundle: .game)
        case .piercing: return String(localized: "Rayo Perforante", bundle: .game)
        case .cryoMirror: return String(localized: "Espejo Criogénico", bundle: .game)
        case .lightPulse: return String(localized: "Pulso de Luz", bundle: .game)
        case .heartPlus: return String(localized: "Corazón de Fotones (+25 vida)", bundle: .game)
        case .photonFlight: return String(localized: "Alas de Fotón (Vuelo 3D)", bundle: .game)
        }
    }

    /// Cómo se usa (se muestra al desbloquearla)
    var howTo: String {
        switch self {
        case .perfectParry: return String(localized: "Sube el Escudo Espejo justo antes de que te llegue un láser: lo devuelves con el doble de daño.", bundle: .game)
        case .laserCore: return String(localized: "Tu láser hace 15% más daño. Se acumula.", bundle: .game)
        case .dash: return String(localized: "Botón 💨 (o Shift): impulso fotónico de 16.5 m/s con invulnerabilidad. Esquivar un láser activa Slow-Mo y +25% batería.", bundle: .game)
        case .shieldPlus: return String(localized: "Tu escudo azul sube 25 puntos más. Se acumula.", bundle: .game)
        case .piercing: return String(localized: "Tu láser atraviesa al primer enemigo y daña al que está detrás.", bundle: .game)
        case .cryoMirror: return String(localized: "El Escudo Espejo se enfría 40% más rápido: puedes sostenerlo más tiempo.", bundle: .game)
        case .lightPulse: return String(localized: "Botón 💫 (o R): invoca una Bola Disco Prismática en el cielo que refracta láseres a todos en 18 m (6 daño + aturdimiento).", bundle: .game)
        case .heartPlus: return String(localized: "Tu vida máxima sube 25 puntos.", bundle: .game)
        case .photonFlight: return String(localized: "Doble toque en Saltar para volar libremente en 3D hacia donde miras y combatir en el aire.", bundle: .game)
        }
    }
}

/// 📜 Un capítulo de la Crónica de Lumi: se cuenta al abrir un cofre, en el orden en que los encuentres.
struct LumiChronicleChapter: Identifiable {
    let id: Int
    let title: String
    let story: String
    let reward: ChronicleReward

    static let all: [LumiChronicleChapter] = [
        LumiChronicleChapter(id: 1,
            title: String(localized: "I · El primer reflejo", bundle: .game),
            story: String(localized: "Dentro del cofre hay un espejo diminuto que aún guarda luz de antes del Apagón. Al tocarlo, Lumi recuerda: los antiguos guardianes no esquivaban la oscuridad… la devolvían.", bundle: .game),
            reward: .perfectParry),
        LumiChronicleChapter(id: 2,
            title: String(localized: "II · Fotones dormidos", bundle: .game),
            story: String(localized: "Un núcleo ámbar late como un corazón. Son fotones que alguien escondió cuando los Fotófagos llegaron. Lumi los absorbe y su láser arde más fuerte.", bundle: .game),
            reward: .laserCore),
        LumiChronicleChapter(id: 3,
            title: String(localized: "III · El paso del viento", bundle: .game),
            story: String(localized: "Un pergamino describe a los mensajeros de luz que cruzaban el salón más rápido que un rayo. \"La sombra no puede tocar lo que no alcanza a ver\", dice la última línea.", bundle: .game),
            reward: .dash),
        LumiChronicleChapter(id: 4,
            title: String(localized: "IV · La coraza de cristal", bundle: .game),
            story: String(localized: "Placas de cristal azul encajan en el escudo de Lumi como si siempre hubieran sido suyas. Una voz débil susurra desde el fondo del cofre: \"No estás sola\".", bundle: .game),
            reward: .shieldPlus),
        LumiChronicleChapter(id: 5,
            title: String(localized: "V · La lente del arquitecto", bundle: .game),
            story: String(localized: "El arquitecto del Salón talló una lente capaz de enfocar la luz sin perderla. Con ella, el rayo de Lumi ya no se detiene en el primer enemigo.", bundle: .game),
            reward: .piercing),
        LumiChronicleChapter(id: 6,
            title: String(localized: "VI · Agua del abismo", bundle: .game),
            story: String(localized: "Un frasco de agua del santuario sumergido, fría como el silencio. Al verterla sobre el Escudo Espejo, el metal deja de quemar.", bundle: .game),
            reward: .cryoMirror),
        LumiChronicleChapter(id: 7,
            title: String(localized: "VII · El latido del Chrono-Core", bundle: .game),
            story: String(localized: "Lumi entiende por fin qué es el Chrono-Core: no es una máquina, es el último amanecer guardado. Una chispa de ese amanecer ahora vive en ella y puede liberarla de golpe.", bundle: .game),
            reward: .lightPulse),
        LumiChronicleChapter(id: 8,
            title: String(localized: "VIII · El nombre del Gólem", bundle: .game),
            story: String(localized: "Grabado en la tapa: el Gólem de Vantablack fue un guardián como Lumi, devorado por la sombra. Saberlo no la asusta. La hace más fuerte.", bundle: .game),
            reward: .heartPlus),
        LumiChronicleChapter(id: 9,
            title: String(localized: "IX · Alas de Fotón", bundle: .game),
            story: String(localized: "Dos prismas ligeros como el aire se funden en la espalda de Lumi. Los antiguos guardianes surcaban el cielo del Salón para enfrentar a la sombra cara a cara.", bundle: .game),
            reward: .photonFlight),
        LumiChronicleChapter(id: 10,
            title: String(localized: "X · Antes del amanecer", bundle: .game),
            story: String(localized: "El último fragmento de la crónica está en blanco. Lumi comprende que el final todavía no está escrito… y que le toca a ella escribirlo.", bundle: .game),
            reward: .shieldPlus)
    ]
}

/// Tarjeta de historia que se muestra antes del minijuego del cofre.
struct ChronicleStoryCard: View {
    let chapter: LumiChronicleChapter
    let chapterNumber: Int
    let onContinue: () -> Void

    var body: some View {
        ZStack {
            Color.black.opacity(0.78).ignoresSafeArea()
            VStack(spacing: 14) {
                Text("📜 CRÓNICA DE LUMI · \(chapterNumber)/\(LumiChronicleChapter.all.count)")
                    .font(.system(size: 11, weight: .black, design: .monospaced))
                    .foregroundStyle(.cyan)
                Text(chapter.title)
                    .font(.system(size: 22, weight: .black, design: .serif))
                    .foregroundStyle(.yellow)
                    .multilineTextAlignment(.center)
                Text(chapter.story)
                    .font(.system(size: 15, weight: .medium, design: .serif))
                    .foregroundStyle(.white.opacity(0.92))
                    .multilineTextAlignment(.center)
                    .fixedSize(horizontal: false, vertical: true)
                HStack(spacing: 6) {
                    Image(systemName: chapter.reward.icon)
                    Text("Recompensa: \(chapter.reward.name)")
                }
                .font(.system(size: 12, weight: .bold))
                .foregroundStyle(.green)
                .padding(.horizontal, 12).padding(.vertical, 6)
                .background(Color.green.opacity(0.15), in: Capsule())
                Button(action: onContinue) {
                    Text("Abrir el cofre")
                        .font(.system(size: 16, weight: .black))
                        .foregroundStyle(.black)
                        .padding(.horizontal, 28).padding(.vertical, 12)
                        .background(Color.yellow, in: Capsule())
                }
            }
            .padding(24)
            .frame(maxWidth: 520)
        }
    }
}

/// 💾 Ranura de partida de Campaña (3 ranuras independientes con oleada, puntaje, cofres, Slow-Mo y crónica).
struct CampaignSaveSlot: Codable, Identifiable, Equatable {
    let id: Int
    var wave: Int = 1
    var score: Int = 0
    var slowMoReserve: Double = 0
    var chronicleChaptersUnlocked: Int = 0
    var openedChestIDs: [Int] = []
    var difficulty: Int = 1
    var isStarted: Bool = false

    static let storageKey = "lumiCampaignSaveSlotsV1"

    static func emptySlots() -> [CampaignSaveSlot] {
        (0..<3).map { CampaignSaveSlot(id: $0) }
    }

    static func loadAll() -> [CampaignSaveSlot] {
        if let data = UserDefaults.standard.data(forKey: storageKey),
           let decoded = try? JSONDecoder().decode([CampaignSaveSlot].self, from: data),
           decoded.count == 3 {
            return decoded
        }
        var slots = emptySlots()
        // Migrar progreso anterior a la Ranura 1 si ya existía
        let oldWave = max(1, UserDefaults.standard.integer(forKey: "campaignCheckpointWave"))
        let oldChronicle = UserDefaults.standard.integer(forKey: "chronicleChaptersUnlocked")
        if oldWave > 1 || oldChronicle > 0 {
            slots[0].wave = oldWave
            slots[0].score = oldWave >= 4 ? max(3000, (oldWave - 1) * 900) : 0
            slots[0].chronicleChaptersUnlocked = oldChronicle
            slots[0].isStarted = true
        }
        return slots
    }

    static func saveAll(_ slots: [CampaignSaveSlot]) {
        if let data = try? JSONEncoder().encode(slots) {
            UserDefaults.standard.set(data, forKey: storageKey)
        }
    }
}

/// 🎙️ Narrador de estudio (reproduce archivos reales .m4a / .mp3 de Flow Voice / ElevenLabs si están en el bundle;
/// desactiva el TTS robótico por defecto para mantener la inmersión cinematográfica).
final class StoryVoiceNarrator {
    static let shared = StoryVoiceNarrator()
    private let synth = AVSpeechSynthesizer()
    private var audioPlayer: AVAudioPlayer?
    var useRoboticTTSFallback: Bool = false

    func playClip(_ clipName: String) {
        stop()
        let url = Bundle.main.url(forResource: clipName, withExtension: "m4a")
            ?? Bundle.main.url(forResource: clipName, withExtension: "mp3")
            ?? Bundle.main.url(forResource: clipName, withExtension: "wav")
        guard let url, let player = try? AVAudioPlayer(contentsOf: url) else { return }
        player.volume = 1.0
        player.prepareToPlay()
        player.play()
        audioPlayer = player
    }

    func speak(_ text: String, languageCode: String, isBoss: Bool = false, clipName: String? = nil) {
        if let clipName {
            let url = Bundle.main.url(forResource: clipName, withExtension: "m4a")
                ?? Bundle.main.url(forResource: clipName, withExtension: "mp3")
                ?? Bundle.main.url(forResource: clipName, withExtension: "wav")
            if url != nil {
                playClip(clipName)
                return
            }
        }
        guard useRoboticTTSFallback else { return }

        let cleaned = text
            .replacingOccurrences(of: "«", with: "")
            .replacingOccurrences(of: "»", with: "")
            .replacingOccurrences(of: "— Umbra", with: "")
            .trimmingCharacters(in: .whitespacesAndNewlines)
        guard !cleaned.isEmpty else { return }

        stop()
        let utterance = AVSpeechUtterance(string: cleaned)
        let bcp47: String = {
            switch languageCode.prefix(2).lowercased() {
            case "es": return "es-MX"
            case "en": return "en-US"
            case "pt": return "pt-BR"
            case "fr": return "fr-FR"
            case "de": return "de-DE"
            case "it": return "it-IT"
            case "ja": return "ja-JP"
            case "ko": return "ko-KR"
            case "zh": return "zh-CN"
            case "hi": return "hi-IN"
            default: return "es-MX"
            }
        }()
        utterance.voice = AVSpeechSynthesisVoice(language: bcp47)
        if isBoss {
            utterance.pitchMultiplier = 0.72
            utterance.rate = 0.45
            utterance.volume = 0.96
        } else {
            utterance.pitchMultiplier = 0.96
            utterance.rate = 0.48
            utterance.volume = 0.92
        }
        synth.speak(utterance)
    }

    func stop() {
        audioPlayer?.stop()
        audioPlayer = nil
        if synth.isSpeaking {
            synth.stopSpeaking(at: .immediate)
        }
    }
}
