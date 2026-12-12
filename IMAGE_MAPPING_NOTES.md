# Menu image mapping update

- The menu and homepage slider now display only dishes with a verified, item-specific image mapping.
- The 37 generated Card 1 images were retained and cropped to remove the large white canvas around each dish.
- Eight additional exact matches use standalone images in `static/restaurant/food/individual/`.
- Unverified generated Card 2–4 catalog images and legacy menu-card crops were removed from the active static image catalog.
- Dishes without a verified image are hidden from the public menu and signature slider; their database records are preserved (not deleted) so existing order/admin history is not damaged.
- Menu and slider images use full-width, `object-fit: cover` frames. No generic food fallback is used.
