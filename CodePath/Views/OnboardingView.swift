import SwiftUI

struct OnboardingView: View {
    @EnvironmentObject var store: AppStore
    @State private var step = 0
    @State private var careerID = "cyber"
    @State private var customCareer = ""

    var body: some View {
        VStack(spacing: 0) {
            TabView(selection: $step) {
                welcome.tag(0)
                careerPicker.tag(1)
                howItWorks.tag(2)
            }
            .tabViewStyle(.page(indexDisplayMode: .always))
            .indexViewStyle(.page(backgroundDisplayMode: .always))

            Button {
                if step < 2 {
                    withAnimation { step += 1 }
                } else {
                    store.progress.careerID = careerID
                    store.progress.customCareer = customCareer
                    store.progress.onboarded = true
                }
            } label: {
                Text(step < 2 ? "Next" : "Start learning")
                    .font(.headline)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 6)
            }
            .buttonStyle(.borderedProminent)
            .padding()
        }
    }

    private var welcome: some View {
        VStack(spacing: 18) {
            Spacer()
            Image(systemName: "chevron.left.forwardslash.chevron.right")
                .font(.system(size: 64, weight: .bold))
                .foregroundStyle(.indigo)
            Text("CodePath").font(.largeTitle.bold())
            Text("Learn to code from zero, one small win at a time. Every lesson shows how it connects to the career you want.")
                .multilineTextAlignment(.center)
                .foregroundStyle(.secondary)
                .padding(.horizontal, 32)
            Text("First course: Python")
                .font(.subheadline.weight(.semibold))
            Spacer()
        }
    }

    private var careerPicker: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 12) {
                Text("Where are you headed?").font(.title.bold())
                Text("Lessons will explain how each skill is used in this field. You can change it any time.")
                    .foregroundStyle(.secondary)
                ForEach(Career.all) { career in
                    Button {
                        careerID = career.id
                    } label: {
                        HStack(spacing: 14) {
                            Image(systemName: career.icon)
                                .font(.title2)
                                .frame(width: 36)
                                .foregroundStyle(.indigo)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(career.name).font(.headline)
                                Text(career.blurb).font(.subheadline).foregroundStyle(.secondary)
                            }
                            Spacer()
                            Image(systemName: careerID == career.id ? "checkmark.circle.fill" : "circle")
                                .foregroundStyle(careerID == career.id ? Color.indigo : Color.secondary)
                        }
                        .padding(14)
                        .background(Color(.secondarySystemBackground), in: RoundedRectangle(cornerRadius: 14))
                    }
                    .buttonStyle(.plain)
                }
                if careerID == "general" {
                    TextField("What field? (e.g. game design, biology)", text: $customCareer)
                        .textFieldStyle(.roundedBorder)
                }
            }
            .padding()
            .padding(.bottom, 40)
        }
    }

    private var howItWorks: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                Text("How it works").font(.title.bold())
                feature("book.fill", "Short lessons", "Read a little, run real Python right on your phone, and answer a quick check.")
                feature("puzzlepiece.fill", "Figure it out", "Each lesson ends with a challenge. Hints unlock one at a time, so you get a nudge without the answer.")
                feature("exclamationmark.bubble.fill", "Errors explained", "When code breaks, you get a plain-English explanation and a tip.")
                feature("briefcase.fill", "Career connection", "See how every skill is used in real jobs.")
                feature("flame.fill", "Grow", "Stretch challenges, reviews of weak spots, XP, levels and streaks keep you improving after the basics.")
            }
            .padding()
            .padding(.bottom, 40)
        }
    }

    private func feature(_ icon: String, _ title: String, _ detail: String) -> some View {
        HStack(alignment: .top, spacing: 14) {
            Image(systemName: icon)
                .font(.title2)
                .foregroundStyle(.indigo)
                .frame(width: 36)
            VStack(alignment: .leading, spacing: 4) {
                Text(title).font(.headline)
                Text(detail).foregroundStyle(.secondary)
            }
        }
    }
}
