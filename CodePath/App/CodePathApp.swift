import SwiftUI

@main
struct CodePathApp: App {
    @StateObject private var store = AppStore()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(store)
                .tint(.indigo)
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

    var body: some View {
        TabView(selection: $store.selectedTab) {
            LearnView()
                .tabItem { Label("Learn", systemImage: "book.fill") }
                .tag(AppTab.learn)
            PracticeView()
                .tabItem { Label("Practice", systemImage: "terminal.fill") }
                .tag(AppTab.practice)
            BuddyView()
                .tabItem { Label("Buddy", systemImage: "face.smiling.inverse") }
                .tag(AppTab.buddy)
            ProgressDashboard()
                .tabItem { Label("Progress", systemImage: "chart.bar.fill") }
                .tag(AppTab.progress)
            ProfileView()
                .tabItem { Label("Profile", systemImage: "person.crop.circle") }
                .tag(AppTab.profile)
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
