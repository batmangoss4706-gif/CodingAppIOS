import SwiftUI

struct BuddyView: View {
    @EnvironmentObject var store: AppStore
    @State private var slot: ItemSlot = .hat
    @State private var pendingBuy: ShopItem?
    @State private var message: String?
    @State private var cheer = false

    private let columns = [GridItem(.adaptive(minimum: 98), spacing: 12)]

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    preview
                    slotPicker
                    LazyVGrid(columns: columns, spacing: 12) {
                        ForEach(Catalog.items(for: slot)) { item in
                            itemCell(item)
                        }
                    }
                    earnInfo
                }
                .padding()
            }
            .navigationTitle("Buddy")
            .confirmationDialog(pendingBuy.map { "Buy \($0.name) for \($0.price) coins?" } ?? "",
                                isPresented: Binding(get: { pendingBuy != nil }, set: { if !$0 { pendingBuy = nil } }),
                                titleVisibility: .visible) {
                Button("Buy and wear it") {
                    if let item = pendingBuy { purchase(item) }
                    pendingBuy = nil
                }
                Button("Cancel", role: .cancel) { pendingBuy = nil }
            }
            .alert(message ?? "", isPresented: Binding(get: { message != nil }, set: { if !$0 { message = nil } })) {
                Button("OK", role: .cancel) { message = nil }
            }
        }
    }

    private var preview: some View {
        VStack(spacing: 10) {
            AvatarView(config: store.progress.avatar, mood: cheer ? .excited : .happy, bounce: cheer)
                .frame(width: 200, height: 200)
                .onTapGesture {
                    cheer = true
                    DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) { cheer = false }
                }
            TextField("Buddy name", text: $store.progress.buddyName)
                .font(.title2.bold())
                .multilineTextAlignment(.center)
                .textInputAutocapitalization(.words)
                .autocorrectionDisabled()
            HStack(spacing: 16) {
                Label("\(store.progress.coins)", systemImage: "dollarsign.circle.fill")
                    .font(.headline)
                    .foregroundStyle(.yellow)
                Label("Level \(store.level.index + 1) · \(store.level.name)", systemImage: "star.fill")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
        }
    }

    private var slotPicker: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(ItemSlot.allCases) { s in
                    Button {
                        withAnimation { slot = s }
                    } label: {
                        Label(s.title, systemImage: s.icon)
                            .font(.subheadline.weight(.semibold))
                            .padding(.horizontal, 12).padding(.vertical, 8)
                            .background(slot == s ? Color.indigo : Color(.secondarySystemBackground), in: Capsule())
                            .foregroundStyle(slot == s ? Color.white : Color.primary)
                    }
                    .buttonStyle(.plain)
                }
            }
        }
    }

    private func itemCell(_ item: ShopItem) -> some View {
        let owned = store.owns(item)
        let equipped = store.isEquipped(item)
        let locked = !owned && store.level.index < item.minLevel
        var previewConfig = store.progress.avatar
        previewConfig.set(item.slot, item.value)

        return Button {
            tap(item)
        } label: {
            VStack(spacing: 6) {
                ZStack(alignment: .topTrailing) {
                    StaticAvatarView(config: previewConfig, showBackground: item.slot == .background)
                        .frame(width: 78, height: 78)
                        .opacity(locked ? 0.45 : 1)
                    if locked {
                        Image(systemName: "lock.fill")
                            .font(.caption)
                            .padding(5)
                            .background(.ultraThinMaterial, in: Circle())
                    }
                }
                Text(item.name).font(.caption.weight(.semibold)).lineLimit(1)
                Group {
                    if equipped {
                        Text("Wearing").foregroundStyle(.green)
                    } else if owned {
                        Text("Owned").foregroundStyle(.secondary)
                    } else if locked {
                        Text("Level \(item.minLevel + 1)").foregroundStyle(.secondary)
                    } else {
                        Label("\(item.price)", systemImage: "dollarsign.circle.fill").foregroundStyle(.orange)
                    }
                }
                .font(.caption2.weight(.bold))
            }
            .padding(8)
            .frame(maxWidth: .infinity)
            .background(Color(.secondarySystemBackground), in: RoundedRectangle(cornerRadius: 14))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(equipped ? Color.indigo : Color.clear, lineWidth: 2))
        }
        .buttonStyle(.plain)
    }

    private var earnInfo: some View {
        Card {
            Label("How to earn coins", systemImage: "dollarsign.circle.fill")
                .font(.subheadline.weight(.bold)).foregroundStyle(.orange)
            Text("Level up: \(Coins.levelReward(1)) coins for Level 2, then 20 more for each level after that.")
            Text("Finish a lesson challenge: \(Coins.lessonReward) coins")
            Text("Beat a stretch challenge: \(Coins.stretchReward) coins")
            Text("Pass a review: \(Coins.reviewReward) coins")
            Text("Some items also need a certain level to unlock.").foregroundStyle(.secondary)
        }
        .font(.subheadline)
    }

    private func tap(_ item: ShopItem) {
        if store.owns(item) {
            withAnimation { store.equip(item) }
            return
        }
        if store.level.index < item.minLevel {
            message = "\(item.name) unlocks at Level \(item.minLevel + 1). Keep going!"
        } else if store.progress.coins < item.price {
            message = "You need \(item.price - store.progress.coins) more coins for \(item.name)."
        } else {
            pendingBuy = item
        }
    }

    private func purchase(_ item: ShopItem) {
        switch store.buy(item) {
        case .bought:
            cheer = true
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.4) { cheer = false }
        case .alreadyOwned:
            store.equip(item)
        case .needsLevel(let n):
            message = "Unlocks at Level \(n)."
        case .needsCoins(let n):
            message = "You need \(n) more coins."
        }
    }
}

/// Buddy without animation, for thumbnails (cheap to draw many at once).
struct StaticAvatarView: View {
    var config: AvatarConfig
    var mood: AvatarMood = .happy
    var showBackground: Bool = true

    var body: some View {
        Canvas { ctx, size in
            var g = ctx
            g.scaleBy(x: size.width / 100, y: size.height / 100)
            AvatarRenderer.draw(&g, config, mood: mood, talk: 0, blink: false, showBackground: showBackground)
        }
        .aspectRatio(1, contentMode: .fit)
    }
}
