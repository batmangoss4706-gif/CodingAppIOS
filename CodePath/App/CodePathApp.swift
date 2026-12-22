import SwiftUI

@main
struct CodePathApp: App {
    @StateObject private var store = AppStore()

    init() { Theme.install() }

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(store)
                .tint(Theme.mustard)
                .foregroundStyle(Theme.text)
                .preferredColorScheme(.dark)
        }
    }
}

struct RootView: View {
    @EnvironmentObject var store: AppStore

    var body: some View {
        Group {
            if store.progress.onboarded {
                MainTabView()
            } else {
                OnboardingView()
            }
        }
        .task { PythonEngine.shared.warmUp() }
    }
}

struct MainTabView: View {
    @EnvironmentObject var store: AppStore
    @State private var practiceOpened = false
    @State private var keyboardUp = false

    var body: some View {
        VStack(spacing: 0) {
            ZStack {
                // Learn and Practice stay alive so half-written code and scroll position survive a tab switch.
                LearnView().modifier(TabVisibility(visible: store.selectedTab == .learn))
                if practiceOpened || store.selectedTab == .practice {
                    PracticeView().modifier(TabVisibility(visible: store.selectedTab == .practice))
                }
                switch store.selectedTab {
                case .buddy: BuddyView()
                case .progress: ProgressDashboard()
                case .profile: ProfileView()
                case .learn, .practice: EmptyView()
                }
            }
            if !keyboardUp { ControlDeck() }
        }
        .consoleBackground()
        .onChange(of: store.selectedTab) { _, tab in
            if tab == .practice { practiceOpened = true }
        }
        .onReceive(NotificationCenter.default.publisher(for: UIResponder.keyboardWillShowNotification)) { _ in keyboardUp = true }
        .onReceive(NotificationCenter.default.publisher(for: UIResponder.keyboardWillHideNotification)) { _ in keyboardUp = false }
    }
}

private struct TabVisibility: ViewModifier {
    let visible: Bool
    func body(content: Content) -> some View {
        content
            .opacity(visible ? 1 : 0)
            .allowsHitTesting(visible)
            .accessibilityHidden(!visible)
    }
}

/// The tab bar, as a row of hardware keys. The current one stays pressed in.
private struct ControlDeck: View {
    @EnvironmentObject var store: AppStore

    var body: some View {
        HStack(spacing: 7) {
            ForEach(AppTab.allCases, id: \.self) { tab in
                let selected = store.selectedTab == tab
                Button {
                    if selected { store.reselectCount += 1 } else { store.selectedTab = tab }
                } label: {
                    VStack(spacing: 3) {
                        Image(systemName: icon(tab)).font(.system(size: 17, weight: .semibold))
                        Text(tab.rawValue.capitalized)
                            .font(.system(size: 11, weight: .semibold))
                            .lineLimit(1).minimumScaleFactor(0.8)
                    }
                    .frame(maxWidth: .infinity, minHeight: 46)
                }
                .buttonStyle(DeckKeyStyle(selected: selected))
                .accessibilityAddTraits(selected ? .isSelected : [])
            }
        }
        .padding(.horizontal, 10)
        .padding(.top, 10)
        .padding(.bottom, 4)
        .background {
            LinearGradient(colors: [Color(hex: "#0E2A32"), Color(hex: "#0A2027")], startPoint: .top, endPoint: .bottom)
                .overlay(alignment: .top) { Rectangle().fill(Color.white.opacity(0.14)).frame(height: 1.5) }
                .ignoresSafeArea(edges: .bottom)
        }
    }

    private func icon(_ tab: AppTab) -> String {
        switch tab {
        case .learn: return "book.fill"
        case .practice: return "terminal.fill"
        case .buddy: return "face.smiling.inverse"
        case .progress: return "chart.bar.fill"
        case .profile: return "person.crop.circle"
        }
    }
}

private struct DeckKeyStyle: ButtonStyle {
    let selected: Bool
    func makeBody(configuration: Configuration) -> some View {
        KeyCap(tone: selected ? .mustard : .casing, pressed: selected || configuration.isPressed, radius: 10, depth: 5) {
            configuration.label
        }
        .contentShape(Rectangle())
        .onChange(of: configuration.isPressed) { _, down in
            if down { Haptics.key() }
        }
    }
}

/// Each tab owns a navigation path so screens can jump to the next lesson.
final class Router: ObservableObject {
    @Published var path = NavigationPath()

    func open(_ lesson: Lesson) {
        path = NavigationPath()
        path.append(lesson)
    }

    func popToRoot() {
        path = NavigationPath()
    }
}
