import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from config.config import DROPPABLE_URL, SORTABLE_URL
from pages.base_page import BasePage


def centre(driver, el):
    return driver.execute_script(
        "var r=arguments[0].getBoundingClientRect();"
        "return [r.left + r.width/2, r.top + r.height/2];", el)


# jQuery UI widgets (Droppable page) listen for plain mouse events
JS_DRAG = """
const el = arguments[0], dx = arguments[1], dy = arguments[2];
const steps = arguments[3], done = arguments[arguments.length - 1];
const r = el.getBoundingClientRect();
const sx = r.left + r.width / 2, sy = r.top + r.height / 2;
function fire(target, type, x, y) {
  target.dispatchEvent(new MouseEvent(type, {
    bubbles: true, cancelable: true, view: window,
    clientX: x, clientY: y, screenX: x, screenY: y,
    button: 0, buttons: type === 'mouseup' ? 0 : 1}));
}
fire(el, 'mouseover', sx, sy);
fire(el, 'mousedown', sx, sy);
let i = 0, x = sx, y = sy;
function step() {
  i++;
  x = sx + dx * i / steps; y = sy + dy * i / steps;
  fire(document, 'mousemove', x, y);
  if (i < steps) { setTimeout(step, 20); }
  else { setTimeout(function () { fire(document, 'mouseup', x, y); setTimeout(done, 500); }, 100); }
}
setTimeout(step, 50);
"""

# React DnD (Sortable page) listens for native HTML5 drag events
JS_HTML5_DRAG = """
const src = arguments[0], tgt = arguments[1], down = arguments[2];
const done = arguments[arguments.length - 1];
const dt = new DataTransfer();
function pt(el, f) { const r = el.getBoundingClientRect();
  return {x: r.left + r.width / 2, y: r.top + r.height * f}; }
function fire(el, type, p) {
  el.dispatchEvent(new DragEvent(type, {bubbles: true, cancelable: true,
    composed: true, dataTransfer: dt, clientX: p.x, clientY: p.y}));
}
const sp = pt(src, 0.5), a = pt(tgt, down ? 0.8 : 0.2), b = pt(tgt, down ? 0.9 : 0.1);
const seq = [
  () => fire(src, 'dragstart', sp),
  () => fire(tgt, 'dragenter', a),
  () => fire(tgt, 'dragover', a),
  () => fire(tgt, 'dragover', b),
  () => fire(tgt, 'drop', b),
  () => fire(src, 'dragend', sp),
];
let i = 0;
function next() {
  if (i < seq.length) { seq[i++](); setTimeout(next, 150); }
  else { setTimeout(done, 500); }
}
next();
"""

# Step through each neighbouring item, like a real mouse would
JS_HTML5_STEPS = """
const sel = arguments[0], from = arguments[1], to = arguments[2];
const done = arguments[arguments.length - 1];
const dt = new DataTransfer();
const items = () => document.querySelectorAll(sel);
const src = items()[from];
function pt(el, f) { const r = el.getBoundingClientRect();
  return {x: r.left + r.width / 2, y: r.top + r.height * f}; }
function fire(el, type, p) {
  el.dispatchEvent(new DragEvent(type, {bubbles: true, cancelable: true,
    composed: true, dataTransfer: dt, clientX: p.x, clientY: p.y}));
}
const down = to > from;
const order = [];
for (let k = from + (down ? 1 : -1); down ? k <= to : k >= to; k += (down ? 1 : -1)) order.push(k);
const seq = [() => fire(src, 'dragstart', pt(src, 0.5))];
order.forEach(k => {
  seq.push(() => { const t = items()[k]; fire(t, 'dragenter', pt(t, down ? 0.7 : 0.3)); });
  seq.push(() => { const t = items()[k]; fire(t, 'dragover', pt(t, down ? 0.8 : 0.2)); });
  seq.push(() => { const t = items()[k]; fire(t, 'dragover', pt(t, down ? 0.9 : 0.1)); });
});
seq.push(() => { const t = items()[to]; fire(t, 'drop', pt(t, down ? 0.9 : 0.1)); });
seq.push(() => fire(src, 'dragend', pt(src, 0.5)));
let i = 0;
function next() {
  if (i < seq.length) { seq[i++](); setTimeout(next, 250); }
  else { setTimeout(done, 600); }
}
next();
"""


def gradual_drag(driver, src, dx, dy, steps=25):
    driver.set_script_timeout(30)
    driver.execute_async_script(JS_DRAG, src, dx, dy, steps)


class DroppablePage(BasePage):
    DRAGGABLE = (By.CSS_SELECTOR, "#simpleDropContainer #draggable")
    SIMPLE_TARGET = (By.CSS_SELECTOR, "#simpleDropContainer #droppable")
    ACCEPT_TAB = (By.ID, "droppableExample-tab-accept")
    ACCEPTABLE = (By.ID, "acceptable")
    NOT_ACCEPTABLE = (By.CSS_SELECTOR, "#acceptDropContainer .drag-box:not(#acceptable)")
    ACCEPT_TARGET = (By.CSS_SELECTOR, "#acceptDropContainer .drop-box")

    def load(self):
        ready = (By.CSS_SELECTOR, "#simpleDropContainer #draggable.ui-draggable")
        for attempt in range(2):
            self.open(DROPPABLE_URL)
            try:
                self.wait(30).until(lambda d: d.find_elements(*ready))
                return self
            except TimeoutException:
                if attempt == 1:
                    raise
        return self

    def drag_until_dropped(self, source_loc, target_loc, attempts=3):
        """Retry the drag if the drop is not registered (slow-loading page)."""
        for _ in range(attempts):
            self.drag_to(source_loc, target_loc)
            try:
                self.wait(4).until(lambda d: "Dropped!" in self.target_text(target_loc))
                return True
            except TimeoutException:
                continue
        return False

    def open_accept_tab(self):
        for _ in range(6):
            self.js_click(self.ACCEPT_TAB)
            time.sleep(1)
            if self.find(self.ACCEPT_TAB).get_attribute("aria-selected") == "true":
                break
        self.wait(10).until(lambda d: d.find_elements(*self.ACCEPTABLE)
                            and d.find_element(*self.ACCEPTABLE).is_displayed())
        self.wait(10).until(lambda d: d.find_elements(
            By.CSS_SELECTOR, "#acceptDropContainer .drop-box.ui-droppable"))

    def drag_to(self, source_loc, target_loc):
        src, tgt = self.find(source_loc), self.find(target_loc)
        self.scroll_to(src)
        sx, sy = centre(self.driver, src)
        tx, ty = centre(self.driver, tgt)
        gradual_drag(self.driver, src, round(tx - sx), round(ty - sy))

    def drag_by_offset(self, source_loc, x, y):
        src = self.find(source_loc)
        self.scroll_to(src)
        gradual_drag(self.driver, src, x, y)

    def target_text(self, target_loc) -> str:
        return self.find(target_loc).text

    def position(self, loc):
        el = self.find(loc)
        return el.location["x"], el.location["y"]


class SortablePage(BasePage):
    ITEMS = (By.CSS_SELECTOR, "#demo-tabpane-list .list-group-item")

    def load(self):
        self.open(SORTABLE_URL)
        self.wait(30).until(lambda d: len(d.find_elements(*self.ITEMS)) >= 6)
        return self

    def order(self) -> list[str]:
        return [e.text for e in self.find_all(self.ITEMS)]

    def drag_item(self, from_index, to_index):
        items = self.find_all(self.ITEMS)
        self.scroll_to(items[len(items) // 2])
        self.driver.set_script_timeout(60)
        self.driver.execute_async_script(
            JS_HTML5_STEPS, "#demo-tabpane-list .list-group-item", from_index, to_index)

    def wait_for_order_change(self, before, timeout=6) -> bool:
        end = time.time() + timeout
        while time.time() < end:
            if self.order() != before:
                return True
            time.sleep(0.3)
        return False
