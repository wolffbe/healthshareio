// The map of medical institutions (M, red) and companies (C, blue).
// The 2020 version used Google Maps with an API key in the page; this uses
// Leaflet and OpenStreetMap, which need no key.
function healthshareMap(elementId, options) {
    options = options || {};
    var map = L.map(elementId, {
        zoomControl: !options.preview,
        dragging: !options.preview,
        scrollWheelZoom: !options.preview,
        doubleClickZoom: !options.preview,
        attributionControl: true
    }).setView([53.5666196, 9.9939329], options.preview ? 12 : 13);

    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(map);

    function pin(label, type) {
        return L.divIcon({
            className: "hs-pin hs-pin-" + type,
            html: "<span><b>" + label + "</b></span>",
            iconSize: [26, 36],
            iconAnchor: [13, 36],
            popupAnchor: [0, -32]
        });
    }

    function popup(point) {
        var div = document.createElement("div");
        var strong = document.createElement("strong");
        strong.textContent = point.name;
        div.appendChild(strong);
        div.appendChild(document.createElement("br"));
        div.appendChild(document.createTextNode(point.address));

        var text = document.createElement("p");
        var amounts = point.disinfectant + " Liter Desinfektionsmittel, " +
            point.gloves + " Paar Handschuhe und " + point.masks + " Schutzmasken!";
        if (point.market === "demand") {
            text.textContent = "Wir benötigen " + amounts;
            div.appendChild(text);
            var btn = document.createElement("a");
            btn.className = "btn btn-default btn-sm";
            btn.textContent = "JETZT HELFEN!";
            btn.href = "/delivery?id=" + encodeURIComponent(point.id);
            div.appendChild(btn);
        } else {
            text.textContent = "Wir bieten " + amounts;
            div.appendChild(text);
        }
        return div;
    }

    fetch("/mapPoints")
        .then(function(response) { return response.json(); })
        .then(function(points) {
            points.forEach(function(point) {
                var medical = point.type === "medical";
                var marker = L.marker([point.lat, point.lng], {
                    icon: pin(medical ? "M" : "C", medical ? "medical" : "company"),
                    title: point.name
                }).addTo(map);
                if (!options.preview) {
                    marker.bindPopup(popup(point));
                }
            });
            document.getElementById(elementId).dataset.points = points.length;
        })
        .catch(function(error) {
            console.warn("Could not load the map points", error);
        });
    return map;
}
