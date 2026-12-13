"""The starting Indian menu. Prices are sample INR amounts."""

STATES = (
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
    "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
    "Uttarakhand", "West Bengal",
)
UNION_TERRITORIES = (
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
)
REGIONS = STATES + UNION_TERRITORIES + ("Across India",)

# Name | Category | Dietary label | INR | Description
CATALOG = """
[Andhra Pradesh]
Gongura Pappu|Mains|veg|190|Toor dal simmered with tangy gongura leaves.
Pesarattu|Breakfast|veg|140|Whole green gram dosa with ginger chutney.
Andhra Kodi Kura|Mains|nonveg|310|Chicken curry with roasted spices and chilli.
Royyala Iguru|Mains|seafood|370|Prawns cooked in a thick onion and spice masala.
[Arunachal Pradesh]
Vegetable Thukpa|Soups|veg|180|Hot noodle broth with greens and vegetables.
Chicken Zan|Mains|nonveg|240|Millet porridge served with chicken and greens.
Khura|Breakfast|veg|130|Monpa-style buckwheat pancakes.
[Assam]
Masor Tenga|Mains|seafood|300|Light, sour Assamese fish curry.
Aloo Pitika|Sides|veg|110|Mashed potato with mustard oil and herbs.
Til Pitha|Traditional snacks|veg|120|Rice rolls filled with sesame and jaggery.
Assam Black Tea|Tea|veg|80|Malty black tea served plain.
[Bihar]
Litti Chokha|Mains|veg|180|Roasted sattu-filled wheat balls with vegetable mash.
Dal Pitha|Traditional snacks|veg|130|Steamed rice dumplings with a spiced lentil filling.
Silao Khaja|Sweets|veg|120|Crisp, layered pastry glazed with sugar syrup.
Sattu Sharbat|Cold drinks|veg|90|Chilled roasted gram drink with lemon and cumin.
[Chhattisgarh]
Chila|Breakfast|veg|120|Savory rice-batter pancakes with chutney.
Fara|Traditional snacks|veg|130|Steamed rice dumplings with a light tempering.
Chousela|Breads|veg|110|Puffed fried rice-flour bread.
[Goa]
Goan Fish Curry|Mains|seafood|330|Fish simmered in tangy coconut curry.
Pork Vindaloo|Mains|nonveg|360|Pork cooked with chilli, garlic and vinegar.
Goan Sanna|Breads|veg|110|Soft, steamed fermented rice cakes.
Bebinca|Sweets|egg|160|Layered coconut dessert containing egg.
[Gujarat]
Undhiyu|Mains|veg|230|Slow-cooked vegetables, beans and fenugreek dumplings.
Khaman|Traditional snacks|veg|110|Fluffy gram-flour squares with mustard tempering.
Handvo|Traditional snacks|veg|130|Savory baked lentil and rice cake with sesame.
Gujarati Thepla|Breads|veg|95|Spiced fenugreek flatbreads.
[Haryana]
Bajra Khichdi|Rice and grains|veg|170|Pearl millet and lentils simmered together.
Bajra Roti|Breads|veg|75|Hand-shaped pearl millet flatbread.
Haryanvi Chaach|Cold drinks|veg|75|Chilled spiced buttermilk.
[Himachal Pradesh]
Himachali Madra|Mains|veg|220|Chickpeas in a spiced yogurt gravy.
Siddu|Traditional snacks|veg|140|Steamed wheat bun served with ghee.
Chha Gosht|Mains|nonveg|350|Himachali lamb cooked in yogurt and gram flour gravy.
Kangra Green Tea|Tea|veg|100|Light green tea from the Kangra Valley.
[Jharkhand]
Dhuska|Traditional snacks|veg|130|Fried rice and lentil cakes served with ghugni.
Rugra Curry|Mains|veg|240|Seasonal local mushrooms in a spiced gravy.
Chilka Roti|Breakfast|veg|115|Soft rice-and-lentil pancakes.
[Karnataka]
Bisi Bele Bath|Rice and grains|veg|180|Spiced rice and lentils finished with ghee.
Mangaluru Buns|Traditional snacks|veg|115|Soft fried banana bread served with chutney.
Neer Dosa|Breakfast|veg|135|Delicate rice crepes with coconut chutney.
Kori Gassi|Mains|nonveg|320|Coastal Karnataka chicken curry with coconut.
[Kerala]
Appam and Vegetable Stew|Breakfast|veg|190|Lacy rice pancakes served with coconut vegetable stew.
Malabar Chicken Biryani|Rice and grains|nonveg|320|Fragrant short-grain rice layered with spiced chicken.
Karimeen Pollichathu|Mains|seafood|420|Pearl spot fish with masala cooked in banana leaf.
Pazham Pori|Traditional snacks|veg|110|Ripe banana fritters.
Kerala Sulaimani|Tea|veg|85|Light black tea with lemon and spices.
Puttu and Kadala Curry|Breakfast|veg|175|Steamed rice and coconut cylinders with black chickpea curry.
Kerala Sadya|Mains|veg|340|A banana-leaf feast with rice, vegetable curries, pickles and papadum.
Kerala Parotta and Beef Fry|Mains|nonveg|345|Flaky parotta with dry-roasted beef, coconut and curry leaves.
Unniyappam|Traditional snacks|veg|110|Small rice, banana and jaggery fritters.
[Madhya Pradesh]
Indori Poha|Breakfast|veg|110|Flattened rice topped with sev and fresh herbs.
Bhutte Ka Kees|Traditional snacks|veg|130|Grated corn cooked with milk and spices.
Dal Bafla|Mains|veg|220|Wheat dumplings baked and served with dal and ghee.
[Maharashtra]
Mumbai Vada Pav|Street food|veg|85|Potato fritter in a soft bun with garlic chutney.
Misal Pav|Street food|veg|150|Spicy sprout curry topped with farsan and served with buns.
Thalipeeth|Breakfast|veg|145|Spiced multigrain flatbread with curd.
Malvani Surmai Curry|Mains|seafood|365|Kingfish cooked in a coastal coconut and spice gravy.
Kanda Bhaji|Traditional snacks|veg|95|Crispy onion fritters.
Mumbai Cutting Chai|Tea|veg|60|A small glass of strong milk tea.
[Manipur]
Eromba|Sides|seafood|150|Mashed vegetables and chillies seasoned with fermented fish.
Singju with Ngari|Traditional snacks|seafood|145|Crunchy vegetable salad seasoned with fermented fish.
Chak-hao Kheer|Sweets|veg|150|Black rice pudding with milk.
[Meghalaya]
Jadoh|Rice and grains|nonveg|270|Khasi rice cooked with pork and aromatics.
Dohneiiong|Mains|nonveg|340|Pork with a dark roasted sesame gravy.
Pukhlein|Traditional snacks|veg|120|Fried rice-flour and jaggery cakes.
[Mizoram]
Vegetable Bai|Mains|veg|175|A light vegetable and bamboo-shoot stew.
Sawhchiar with Chicken|Rice and grains|nonveg|250|Comforting rice porridge simmered with chicken.
Sa-um Vawksa|Mains|nonveg|325|Mizo-style pork cooked with fermented pork fat.
[Nagaland]
Smoked Pork with Axone|Mains|nonveg|360|Smoked pork cooked with fermented soybean and chilli.
Chicken Amrusu|Rice and grains|nonveg|250|Rice porridge with chicken and local aromatics.
Galho with Greens|Rice and grains|veg|180|Rice and greens cooked into a soft one-pot meal.
[Odisha]
Dalma|Mains|veg|190|Lentils and seasonal vegetables with roasted spices.
Pakhala Bhata|Rice and grains|veg|170|Water-soaked rice served with vegetarian sides.
Chhena Poda|Sweets|veg|155|Baked fresh cheese dessert with a caramelized crust.
Machha Besara|Mains|seafood|315|Fish cooked in a mustard-based gravy.
[Punjab]
Sarson da Saag and Makki di Roti|Mains|veg|240|Mustard greens served with maize flatbread.
Amritsari Chole Kulche|Street food|veg|210|Chickpea curry with a stuffed baked kulcha.
Tandoori Chicken|Tandoor|nonveg|340|Spiced yogurt-marinated chicken roasted in the tandoor.
Amritsari Fish|Street food|seafood|315|Fish fried in a spiced gram-flour coating.
Punjabi Sweet Lassi|Cold drinks|veg|105|Chilled sweet yogurt drink.
[Rajasthan]
Dal Baati Churma|Mains|veg|255|Baked wheat balls with lentils and sweet churma.
Pyaaz Kachori|Traditional snacks|veg|95|Flaky fried pastry with a spiced onion filling.
Laal Maas|Mains|nonveg|390|Mutton curry flavored with Mathania-style red chilli.
Ghewar|Sweets|veg|150|Honeycomb-shaped fried sweet soaked in syrup.
[Sikkim]
Steamed Vegetable Momos|Traditional snacks|veg|145|Steamed vegetable dumplings with chilli chutney.
Gundruk Soup|Soups|veg|160|Tangy soup of fermented leafy greens.
Chicken Thenthuk|Soups|nonveg|235|Hand-pulled noodle soup with chicken.
Temi Black Tea|Tea|veg|100|Black tea from Sikkim's Temi tea garden.
[Tamil Nadu]
Idli and Sambar|Breakfast|veg|115|Steamed rice cakes with lentil stew and chutney.
Kuzhi Paniyaram|Traditional snacks|veg|130|Pan-cooked rice and lentil batter bites.
Chettinad Chicken|Mains|nonveg|335|Chicken curry with roasted coconut and spices.
Nanjil Fish Curry|Mains|seafood|330|Fish curry in a tangy coconut and tamarind gravy.
Degree Filter Coffee|Coffee|veg|90|Strong South Indian filter coffee with milk.
Nilgiri Black Tea|Tea|veg|90|Bright, fragrant tea from the Nilgiri hills.
[Telangana]
Hyderabadi Chicken Dum Biryani|Rice and grains|nonveg|335|Basmati and chicken cooked together under a sealed lid.
Sarva Pindi|Traditional snacks|veg|130|Crispy rice-flour pancake with peanuts and spices.
Sakinalu|Traditional snacks|veg|110|Crunchy hand-shaped rice flour and sesame spirals.
Hyderabadi Irani Chai|Tea|veg|95|Slow-brewed creamy milk tea.
[Tripura]
Chicken Mosdeng|Sides|nonveg|200|Shredded chicken tossed with chillies, onions and herbs.
Mui Borok Fish Stew|Mains|seafood|265|Vegetables seasoned with fermented fish.
Awan Bangwi|Traditional snacks|veg|125|Rice and nuts steamed in a leaf parcel.
[Uttar Pradesh]
Awadhi Galouti Kebab|Tandoor|nonveg|320|Soft minced-meat kebabs with aromatic spices.
Banarasi Tamatar Chaat|Street food|veg|125|Spiced tomato chaat with crisp toppings.
Bedmi Puri and Aloo|Breakfast|veg|155|Lentil-stuffed fried bread with potato curry.
Agra Petha|Sweets|veg|100|Candied ash gourd.
[Uttarakhand]
Kafuli|Mains|veg|190|Garhwali greens cooked into a thick gravy.
Jhangora Kheer|Sweets|veg|145|Barnyard millet pudding with milk.
Aloo Ke Gutke|Traditional snacks|veg|125|Kumaoni potatoes tossed with roasted spices.
Bhang Ki Chutney|Sides|veg|55|Kumaoni toasted hemp-seed chutney.
[West Bengal]
Shorshe Ilish|Mains|seafood|425|Hilsa cooked in a pungent mustard sauce.
Kosha Mangsho|Mains|nonveg|390|Slow-cooked Bengali mutton with a rich spice gravy.
Aloo Posto|Sides|veg|160|Potatoes cooked with poppy-seed paste.
Bengali Jhalmuri|Street food|veg|95|Spiced puffed rice tossed with mustard oil.
Mishti Doi|Sweets|veg|135|Set sweetened Bengali yogurt.
Darjeeling First Flush|Tea|veg|130|Delicate spring-harvest black tea.
[Andaman and Nicobar Islands]
Island Coconut Fish Curry|Mains|seafood|350|Fish simmered in coconut gravy with coastal spices.
[Chandigarh]
Paneer Tikka|Tandoor|veg|250|Marinated paneer and peppers roasted in the tandoor.
[Dadra and Nagar Haveli and Daman and Diu]
Daman Masala Prawns|Mains|seafood|360|Coastal prawns tossed with garlic and chilli masala.
[Delhi]
Old Delhi Butter Chicken|Mains|nonveg|340|Tandoori chicken in a buttery tomato sauce.
Delhi Aloo Tikki Chaat|Street food|veg|130|Potato patties topped with yogurt and chutneys.
[Jammu and Kashmir]
Kashmiri Rogan Josh|Mains|nonveg|390|Lamb braised with Kashmiri spices.
Kashmiri Dum Aloo|Mains|veg|215|Baby potatoes simmered in a Kashmiri spice gravy.
Kashmiri Kahwa|Tea|veg|120|Green tea with saffron, cardamom and almond.
Noon Chai|Tea|veg|95|Pink Kashmiri salted milk tea.
[Ladakh]
Vegetable Skyu|Mains|veg|185|Hand-shaped wheat pasta stewed with vegetables.
Ladakhi Butter Tea|Tea|veg|105|Churned tea with butter and salt.
[Lakshadweep]
Tuna Coconut Curry|Mains|seafood|345|Tuna simmered with coconut, chilli and spices.
[Puducherry]
Pondicherry Creole Prawn Curry|Mains|seafood|370|Prawns cooked with coconut and warming spices.
[Across India]
Masala Chai|Tea|veg|70|Milk tea brewed with ginger, cardamom and whole spices.
Adrak Chai|Tea|veg|70|Milk tea with freshly crushed ginger.
Elaichi Chai|Tea|veg|70|Milk tea scented with green cardamom.
Tulsi Ginger Infusion|Tea|veg|85|A caffeine-free brew of holy basil and ginger.
Lemon Black Tea|Tea|veg|80|Black tea finished with fresh lemon.
Masala Samosa|Traditional snacks|veg|75|Crisp pastry filled with spiced potato and peas.
Vegetable Pakora|Traditional snacks|veg|110|Vegetables fried in a spiced gram-flour batter.
Gulab Jamun|Sweets|veg|105|Fried milk dumplings in cardamom syrup.
Jeera Rice|Rice and grains|veg|130|Basmati rice tempered with cumin.
Tandoori Roti|Breads|veg|60|Whole-wheat flatbread cooked in the tandoor.
"""

def entries():
    region = None
    for line in CATALOG.strip().splitlines():
        if line.startswith("[") and line.endswith("]"):
            region = line[1:-1]
            continue
        name, category, diet, price, description = line.split("|")
        yield region, name, category, diet, price, description

