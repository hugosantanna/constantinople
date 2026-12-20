// A single optional annotation on the original PNG. No canvas, image edits or pixel reads.
"use strict";
window.ReviewRegion = (() => {
    const clamp = (value, low, high) => Math.max(low, Math.min(high, value));

    function valid(note) {
        if (!Object.hasOwn(note, "region")) return true;
        const box = note.region;
        if (!box || typeof box !== "object" || Array.isArray(box) || Object.keys(box).length !== 4 ||
            !/^[a-f0-9]{64}$/.test(note.image)) return false;
        const {x,y,w,h} = box;
        return [x,y,w,h].every(Number.isFinite) && x >= 0 && y >= 0 && w > 0 && h > 0 &&
            x < x+w && y < y+h && x+w <= 1 && y+h <= 1;
    }

    function pixels(box, [width,height]) {
        const x = clamp(Math.round(box.x*width), 0, width-1);
        const y = clamp(Math.round(box.y*height), 0, height-1);
        return {x, y, w:clamp(Math.round(box.w*width),1,width-x),
                      h:clamp(Math.round(box.h*height),1,height-y)};
    }
    function describe(box, size) {
        const {x,y,w,h} = size ? pixels(box,size) : box;
        return (size ? "Area in source pixels" : "Area in image fractions") +
            " from top left · x="+x+" y="+y+" w="+w+" h="+h;
    }

    // Called after the viewer replaces the capture. Only Single supplies a figure.
    function mount(host, figure, size, saved, save) {
        host.replaceChildren();
        host.hidden = !figure;
        if (!figure) return null;
        const [width,height] = size;
        let draft = null, drag = null, visible = true;
        const add = (parent, tag, name, text="") => {
            const el = document.createElement(tag);
            el.className = "region-"+name;
            el.textContent = text;
            parent.append(el);
            return el;
        };
        const tools = add(host,"div","tools");
        const mark = add(tools,"button","mark");
        const toggle = add(tools,"button","toggle");
        const clear = add(tools,"button","clear");
        const help = add(host,"div","help","Drag to mark. Arrows move, Shift + arrows resize. Hold Ctrl for 10 px steps. Enter saves, Esc cancels.");
        const readout = add(host,"output","size");
        const layer = add(figure,"div","layer");
        const frame = add(layer,"div","frame");
        help.id = "regionHints";
        layer.setAttribute("role","group");
        layer.setAttribute("aria-label","Mark an area on the first design");
        layer.setAttribute("aria-describedby",help.id);
        layer.ondblclick = e => e.stopPropagation();
        const normalize = ({x,y,w,h}) => ({x:x/width, y:y/height, w:w/width, h:h/height});
        function draw() {
            const box = draft ? normalize(draft) : saved;
            layer.hidden = !box || (!visible && !draft);
            layer.classList.toggle("drawing", !!draft);
            layer.tabIndex = draft ? 0 : -1;
            mark.textContent = draft ? "Save area" : saved ? "Edit area" : "Mark area";
            toggle.hidden = !!draft || !saved;
            toggle.textContent = visible ? "Hide area" : "Show area";
            clear.hidden = !saved && !draft;
            clear.textContent = draft ? "Cancel" : "Clear area";
            help.hidden = !draft;
            readout.hidden = !box;
            if (!box) return;
            Object.assign(frame.style, {left:100*box.x+"%",top:100*box.y+"%",
                                       width:100*box.w+"%",height:100*box.h+"%"});
            readout.textContent = describe(box,size);
        }
        function finish(value) {
            if (!figure.isConnected) return;
            draft = drag = null;
            if (value !== undefined) {
                saved = value;
                visible = true;
                save(value);
            }
            draw();
            mark.focus({preventScroll:true});
        }
        mark.onclick = () => {
            if (draft) return finish(normalize(draft));
            draft = pixels(saved || {x:.375,y:.375,w:.25,h:.25}, size);
            draw();
            layer.focus();
        };
        toggle.onclick = () => {visible = !visible; draw();};
        clear.onclick = () => finish(draft ? undefined : null);
        layer.onkeydown = e => {
            if (!draft || drag) return;
            const step = e.ctrlKey ? 10 : 1;
            const dx = e.key==="ArrowRight" ? step : e.key==="ArrowLeft" ? -step : 0;
            const dy = e.key==="ArrowDown" ? step : e.key==="ArrowUp" ? -step : 0;
            if (!dx && !dy && e.key!=="Enter" && e.key!=="Escape") return;
            e.preventDefault();
            e.stopPropagation();
            if (e.key==="Escape") return finish();
            if (e.key==="Enter") return finish(normalize(draft));
            const {x,y,w,h} = draft;
            draft = e.shiftKey ? {x,y,w:clamp(w+dx,1,width-x),h:clamp(h+dy,1,height-y)} :
                {x:clamp(x+dx,0,width-w),y:clamp(y+dy,0,height-h),w,h};
            draw();
        };
        function point(e) {
            const rect = layer.getBoundingClientRect();
            return {x:clamp(Math.round((e.clientX-rect.left)*width/rect.width),0,width),
                    y:clamp(Math.round((e.clientY-rect.top)*height/rect.height),0,height)};
        }
        layer.onpointerdown = e => {
            if (!draft || drag || !e.isPrimary || e.button!==0) return;
            layer.setPointerCapture(e.pointerId);
            drag = {id:e.pointerId, start:point(e), before:draft};
        };
        layer.onpointermove = layer.onpointerup = e => {
            if (drag?.id !== e.pointerId) return;
            const a = drag.start, b = point(e);
            const w = Math.abs(a.x-b.x), h = Math.abs(a.y-b.y);
            draft = w && h ? {x:Math.min(a.x,b.x),y:Math.min(a.y,b.y),w,h} : drag.before;
            if (e.type==="pointerup") {
                drag = null;
                if (w && h) return finish(normalize(draft));
            }
            draw();
        };
        layer.onpointercancel = layer.onlostpointercapture = e => {
            if (drag?.id !== e.pointerId) return;
            draft = drag.before;
            drag = null;
            draw();
        };
        draw();
        return () => {
            if (!draft) return false;
            finish();
            return true;
        };
    }
    return {valid,describe,mount};
})();
