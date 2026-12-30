// Draws the character sheet in Illustrator. Run through src/illustrator/make_sheet.ps1
// ROOT is set by the caller, e.g. "C:/.../spacefarm"
function Color(hex) {
    var c = new RGBColor();
    c.red = parseInt(hex.substr(0, 2), 16); c.green = parseInt(hex.substr(2, 2), 16); c.blue = parseInt(hex.substr(4, 2), 16);
    return c;
}

function CharacterSheet(root) {
    this.root = root; this.W = 1600; this.H = 1000;
    this.doc = app.documents.add(DocumentColorSpace.RGB, this.W, this.H);
}
CharacterSheet.prototype.style = function (p, fill, stroke, width) {
    p.filled = !!fill; if (fill) p.fillColor = Color(fill);
    p.stroked = !!stroke; if (stroke) { p.strokeColor = Color(stroke); p.strokeWidth = width || 3; }
    return p;
};
CharacterSheet.prototype.box = function (x, y, w, h, r, fill, stroke, width) {
    return this.style(this.doc.pathItems.roundedRectangle(this.H - y, x, w, h, r, r), fill, stroke, width);
};
CharacterSheet.prototype.disc = function (cx, cy, r, fill, stroke, width) {
    return this.style(this.doc.pathItems.ellipse(this.H - cy + r, cx - r, 2 * r, 2 * r), fill, stroke, width);
};
CharacterSheet.prototype.star = function (cx, cy, r, fill) {
    return this.style(this.doc.pathItems.star(cx, this.H - cy, r, r * 0.5, 5), fill, null);
};
CharacterSheet.prototype.text = function (s, cx, y, size, hex) {
    var t = this.doc.textFrames.add();
    t.contents = s; t.textRange.characterAttributes.size = size; t.textRange.characterAttributes.fillColor = Color(hex);
    for (var i = 0, f = ["ArialRoundedMTBold", "Arial-BoldMT", "MyriadPro-Bold"]; i < f.length; i++) {
        try { t.textRange.characterAttributes.textFont = app.textFonts.getByName(f[i]); break; } catch (e) {}
    }
    t.textRange.paragraphAttributes.justification = Justification.CENTER;
    t.position = [cx - t.width / 2, this.H - y];
    return t;
};
CharacterSheet.prototype.picture = function (file, cx, cy, size) {
    var p = this.doc.placedItems.add();
    p.file = new File(file); p.width = size; p.height = size;
    p.position = [cx - size / 2, this.H - cy + size / 2];
    p.embed();
};
CharacterSheet.prototype.card = function (x, y, w, h, hero) {
    this.box(x, y, w, h, 28, hero.tint, "7A5147", 4);
    this.disc(x + w / 2, y + h * 0.44, Math.min(w, h) * 0.36, "FFF9F0", null);
    this.star(x + 34, y + 36, 13, "FFCB57");
    this.picture(this.root + "/media/" + hero.id + "/" + hero.id + "_portrait.png", x + w / 2, y + h * 0.405, Math.min(w, h) * hero.zoom * 0.9);
    this.box(x + 24, y + h - 84, w - 48, 64, 20, "FFF9F0", "7A5147", 3);
    this.text(hero.title, x + w / 2, y + h - 78, 22, "6B4438");
    this.text(hero.moves, x + w / 2, y + h - 48, 12.5, "8A6A5C");
};
CharacterSheet.prototype.draw = function () {
    this.style(this.doc.pathItems.rectangle(this.H, 0, this.W, this.H), "CFC3EE", null);
    for (var i = 0; i < 60; i++) this.disc((i * 373) % this.W, (i * 211) % this.H, 1.5 + i % 3, "FFF9F0", null);
    this.box(520, 26, 560, 74, 30, "FFF9F0", "7A5147", 4);
    this.text("SPACE FARM", 800, 38, 40, "6B4438");
    var big = 370, cast = [
        { id: "boy", title: "Boy", moves: "idle  walk  run  wave  water  harvest  cheer", tint: "BFE6DC", zoom: 1.0 },
        { id: "girl", title: "Girl", moves: "idle  walk  run  wave  water  harvest  cheer", tint: "F8CFDB", zoom: 1.0 },
        { id: "sheep", title: "Space Sheep", moves: "idle  walk  eat  jump", tint: "F6E3C4", zoom: 1.05 },
        { id: "lamb", title: "Lamb", moves: "idle  walk  eat  jump", tint: "DDD0F6", zoom: 0.95 },
        { id: "space_chicken", title: "Space Chicken", moves: "idle  walk  peck  flutter", tint: "BFDDF0", zoom: 1.1 },
        { id: "chick", title: "Chick", moves: "idle  walk  peck  flutter", tint: "FBEBB6", zoom: 0.9 }];
    for (i = 0; i < 6; i++) this.card(60 + (i % 3) * 505, 130 + Math.floor(i / 3) * 425, 470, 400, cast[i]);
};
CharacterSheet.prototype.save = function () {
    var base = this.root + "/media/character_sheet", o = new ExportOptionsPNG24();
    this.doc.saveAs(new File(base + ".ai"), new IllustratorSaveOptions());
    o.artBoardClipping = true; o.horizontalScale = 150; o.verticalScale = 150; o.transparency = false;
    this.doc.exportFile(new File(base + ".png"), ExportType.PNG24, o);
    this.doc.close(SaveOptions.DONOTSAVECHANGES);
};
var sheet = new CharacterSheet(ROOT);
sheet.draw(); sheet.save(); "sheet saved";
