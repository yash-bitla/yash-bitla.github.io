// The map on /cafes/. The cafes come from content/cafes.toml, through the JSON block in the page.
(async () => {
  const box = document.getElementById("cafe-map");
  const cafes = JSON.parse(document.getElementById("cafe-data").textContent);
  const media = (query) => matchMedia(query).matches;
  const color = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const accent = color("--accent"), background = color("--bg"), text = color("--text");

  const boundsOf = (list) =>
    list.reduce((bounds, cafe) => bounds.extend([cafe.lon, cafe.lat]), new maplibregl.LngLatBounds());

  let map;
  try {
    const theme = media("(prefers-color-scheme: dark)") ? "dark" : "positron";
    const response = await fetch(`https://tiles.openfreemap.org/styles/${theme}`);
    if (!response.ok) throw new Error(`map style: ${response.status}`);
    const style = await response.json();
    // Names in Latin letters only. Without this, the map downloads letters for every alphabet.
    for (const layer of style.layers) {
      if (JSON.stringify(layer.layout?.["text-field"] ?? "").includes("name")) {
        layer.layout["text-field"] = ["coalesce", ["get", "name:en"], ["get", "name:latin"], ""];
      }
    }
    box.hidden = false;
    map = new maplibregl.Map({
      container: "map", style, bounds: boundsOf(cafes), fitBoundsOptions: { padding: 40 },
      attributionControl: { compact: true }, dragRotate: false, pitchWithRotate: false,
      cooperativeGestures: true, // the page scrolls past the map: zoom needs Ctrl or Cmd, or two fingers
    });
  } catch (error) {
    box.hidden = true; // the list stays
    console.error(error);
    return;
  }
  map.touchZoomRotate.disableRotation();
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "bottom-left");

  // A long flight downloads the streets of every view on the way. So a long move jumps,
  // and only a short move is animated.
  const moveTo = (camera) => {
    const far = Math.abs(camera.zoom - map.getZoom()) > 3;
    if (far || media("(prefers-reduced-motion: reduce)")) map.jumpTo(camera);
    else map.easeTo({ ...camera, duration: 600 });
  };

  const cameraFor = (place) => map.cameraForBounds(
    boundsOf(place ? cafes.filter((cafe) => cafe.city === place) : cafes),
    { padding: place ? 60 : 40, maxZoom: 14 },
  );

  const popup = new maplibregl.Popup({ closeButton: false, offset: 12, maxWidth: "240px" });
  const buttons = box.querySelectorAll("button[data-place]");
  for (const button of buttons) {
    button.addEventListener("click", () => {
      for (const other of buttons) other.setAttribute("aria-pressed", other === button);
      popup.remove();
      moveTo(cameraFor(button.dataset.place));
    });
  }

  map.once("style.load", () => {
    const fold = () => box.querySelector(".maplibregl-ctrl-attrib")?.classList.remove("maplibregl-compact-show");
    fold();
    map.once("idle", fold);

    map.addSource("cafes", {
      type: "geojson", cluster: true, clusterRadius: 26, clusterMaxZoom: 12,
      data: {
        type: "FeatureCollection",
        features: cafes.map((cafe) => ({
          type: "Feature", properties: cafe, geometry: { type: "Point", coordinates: [cafe.lon, cafe.lat] },
        })),
      },
    });
    const font = ["Noto Sans Regular"], grouped = ["has", "point_count"], single = ["!", grouped];
    map.addLayer({
      id: "group", type: "circle", source: "cafes", filter: grouped,
      paint: {
        "circle-color": accent, "circle-radius": ["interpolate", ["linear"], ["get", "point_count"], 2, 13, 30, 20],
        "circle-stroke-width": 4, "circle-stroke-color": accent, "circle-stroke-opacity": 0.25,
      },
    });
    map.addLayer({
      id: "count", type: "symbol", source: "cafes", filter: grouped,
      layout: { "text-field": ["get", "point_count"], "text-size": 13, "text-font": font, "text-allow-overlap": true },
      paint: { "text-color": background },
    });
    map.addLayer({
      id: "pin", type: "circle", source: "cafes", filter: single,
      paint: { "circle-color": accent, "circle-radius": 7, "circle-stroke-width": 2, "circle-stroke-color": background },
    });
    map.addLayer({
      id: "name", type: "symbol", source: "cafes", filter: single, minzoom: 12.5,
      layout: {
        "text-field": ["get", "name"], "text-size": 12.5, "text-font": font,
        "text-variable-anchor": ["left", "right", "top", "bottom"], "text-radial-offset": 0.9, "text-justify": "auto",
      },
      paint: { "text-color": text, "text-halo-color": background, "text-halo-width": 1.5 },
    });

    map.on("click", "group", async (event) => {
      const feature = event.features[0];
      const zoom = await map.getSource("cafes").getClusterExpansionZoom(feature.properties.cluster_id);
      moveTo({ center: feature.geometry.coordinates, zoom: zoom + 0.3 });
    });
    map.on("click", "pin", (event) => {
      const feature = event.features[0], cafe = feature.properties;
      const card = document.createElement("div"), name = document.createElement("b"), link = document.createElement("a");
      name.textContent = cafe.name;
      link.textContent = "Open in Google Maps";
      link.href = cafe.link;
      card.append(name, `${cafe.area}, ${cafe.city}`, document.createElement("br"), link);
      popup.setLngLat(feature.geometry.coordinates).setDOMContent(card).addTo(map);
    });
    for (const layer of ["group", "pin"]) {
      map.on("mouseenter", layer, () => { map.getCanvas().style.cursor = "pointer"; });
      map.on("mouseleave", layer, () => { map.getCanvas().style.cursor = ""; });
    }
  });
})();
