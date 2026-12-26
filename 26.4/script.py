import os
import io
import json
import zipfile
import numpy
import math
import unicodedata
import urllib.request
import PIL.Image
import shutil
import colorsys

def main():
   target_version = '26.4'
   jar_target = '26.4'
   export_version = '26.4'
   version_folder = os.path.expanduser('~/Library/Application Support/minecraft/versions')
   item_list = download_json(f'https://raw.githubusercontent.com/misode/mcmeta/{target_version}-registries/item/data.json', f'../cache/items-{target_version}.json')
   banner_list = download_json(f'https://raw.githubusercontent.com/misode/mcmeta/{target_version}-registries/banner_pattern/data.json', f'../cache/banners-{target_version}.json')
   pot_list = download_json(f'https://raw.githubusercontent.com/misode/mcmeta/{target_version}-registries/decorated_pot_pattern/data.json', f'../cache/pots-{target_version}.json')
   item_list.remove('air')
   jar_path = os.path.join(version_folder, jar_target, f'{jar_target}.jar')
   space_provider = {}
   font = [{"type":"space","advances":space_provider}]
   model_cache = {}
   char_cache = {'prev':0,'generated':{},'external':{},'spaces':{}}
   small_space = get_space(space_provider, char_cache, 1)
   two_space = get_space(space_provider, char_cache, 2)
   one_space = get_space(space_provider, char_cache, 3)
   tooltip_push_fwd = get_space(space_provider, char_cache, 8)
   almost_next_slot = get_space(space_provider, char_cache, 14)
   next_slot = get_space(space_provider, char_cache, 15)
   empty_slot = get_space(space_provider, char_cache, 18)
   back_a_tad = get_space(space_provider, char_cache, -1)
   overlay_offset = get_space(space_provider, char_cache, -3)
   tooltip_push_back = get_space(space_provider, char_cache, -4)
   num_back6 = get_space(space_provider, char_cache, -6)
   one_count_overlay = get_space(space_provider, char_cache, -7)
   dura_overlay = get_space(space_provider, char_cache, -16)
   banner_overlay = get_space(space_provider, char_cache, -17)
   row_end = get_space(space_provider, char_cache, -162)
   # start the background at -7, not -4: its right edge must stay within the 170px where 26.4 wraps
   # item tooltips, or boxes the data pack hasn't refreshed to split_lines:false break into strips
   tooltip_start = get_space(space_provider, char_cache, -7)
   lang = {"ethan-arrowood.shulker_preview.translate":"%2$s"}
   for tex, tip, bottom in [('shulker_box', 'shulker', 20), ('generic_54', 'ender', 27)]:
      ascent = 8
      slices = [{'height':8,'range':[0]},{'height':8,'range':[2,3,4,5,6,7,8,bottom]}]
      text = ''
      for section in slices:
         for include in section['range']:
            positive = ['\u0000'] * (256 // section['height'])
            negative = ['\u0000'] * (256 // section['height'])
            pos = next_char(char_cache)
            neg = next_char(char_cache)
            positive[include] = pos
            negative[include] = neg
            font.append({"type": "bitmap", "file": f"minecraft:gui/container/{tex}.png", "ascent": ascent, "height": section['height'], "chars": positive})
            font.append({"type": "bitmap", "file": f"minecraft:gui/container/{tex}.png", "ascent": -32768, "height": -section['height'], "chars": negative})
            ascent -= section['height']
            text += pos + neg + overlay_offset
      lang[f"ethan-arrowood.shulker_preview.{tip}_tooltip"] = tooltip_start + text + tooltip_push_fwd
   lang['ethan-arrowood.shulker_preview.empty_slot'] = empty_slot
   lang['ethan-arrowood.shulker_preview.row_end'] = row_end
   lang['ethan-arrowood.shulker_preview.overlay'] = back_a_tad
   lang['ethan-arrowood.shulker_preview.overlay_done'] = small_space
   missingno = new_sprite(char_cache, True)
   char_cache['generated']['ethan-arrowood.shulker_preview:missingno'] = missingno
   for row in range(0, 3):
      lang[f'ethan-arrowood.shulker_preview.missingno.{row}'] = missingno['rows'][row] + missingno['negative'] + next_slot
   special_render_tag = ['#ethan-arrowood.shulker_preview:special_render/overrides']
   override_items = {}
   hardcoded_items = {
      'grass_colored': {"vine":0x48b518,"lily_pad":0x71c35c,"short_grass":0x7bbd6b,"fern":0x7bbd6b,"tall_grass":0x7bbd6b,"large_fern":0x7bbd6b,"bush":0x7bbd6b}
   }
   potion_colors = {"speed":3402751,"slowness":9154528,"haste":14270531,"mining_fatigue":4866583,"strength":16762624,"instant_health":16262179,"instant_damage":11101546,"jump_boost":16646020,"nausea":5578058,"regeneration":13458603,"resistance":9520880,"fire_resistance":0xFF9900,"water_breathing":10017472,"invisibility":0xF6F6F6,"blindness":2039587,"night_vision":12779366,"hunger":5797459,"weakness":0x484D48,"poison":8889187,"wither":7561558,"health_boost":16284963,"absorption":0x2552A5,"saturation":16262179,"glowing":9740385,"levitation":0xCEFFFF,"luck":5882118,"unluck":12624973,"slow_falling":15978425,"conduit_power":1950417,"dolphins_grace":8954814,"bad_omen":745784,"hero_of_the_village":0x44FF44,"darkness":2696993,"trial_omen":0x16A6A6,"raid_omen":14565464,"wind_charged":12438015,"weaving":7891290,"oozing":10092451,"infested":9214860}
   for name in potion_colors:
      color = potion_colors[name]
      potion_colors[name] = ((color//256//256)%256, (color//256)%256, color%256, 1)
   potion_contents = {"water":{},"mundane":{},"thick":{},"awkward":{},"night_vision":{"night_vision":1},"long_night_vision":{"night_vision":1},"invisibility":{"invisibility":1},"long_invisibility":{"invisibility":1},"leaping":{"jump_boost":1},"long_leaping":{"jump_boost":1},"strong_leaping":{"jump_boost":2},"fire_resistance":{"fire_resistance":1},"long_fire_resistance":{"fire_resistance":1},"swiftness":{"speed":1},"long_swiftness":{"speed":1},"strong_swiftness":{"speed":2},"slowness":{"slowness":1},"long_slowness":{"slowness":1},"strong_slowness":{"slowness":4},"turtle_master":{"slowness":4,"resistance":3},"long_turtle_master":{"slowness":4,"resistance":3},"strong_turtle_master":{"slowness":6,"resistance":4},"water_breathing":{"water_breathing":1},"long_water_breathing":{"water_breathing":1},"healing":{"instant_health":1},"strong_healing":{"instant_health":2},"harming":{"instant_damage":1},"strong_harming":{"instant_damage":2},"poison":{"poison":1},"long_poison":{"poison":1},"strong_poison":{"poison":2},"regeneration":{"regeneration":1},"long_regeneration":{"regeneration":1},"strong_regeneration":{"regeneration":2},"strength":{"strength":1},"long_strength":{"strength":1},"strong_strength":{"strength":2},"weakness":{"weakness":1},"long_weakness":{"weakness":1},"luck":{"luck":1},"slow_falling":{"slow_falling":1},"long_slow_falling":{"slow_falling":1},"wind_charged":{"wind_charged":1},"weaving":{"weaving":1},"oozing":{"oozing":1},"infested":{"infested":1}}
   for name,effects in potion_contents.items():
      if name not in potion_colors:
         total = [0,0,0]
         count = 0
         for effect,level in effects.items():
            r,g,b,_ = potion_colors[effect]
            total[0] += r * level
            total[1] += g * level
            total[2] += b * level
            count += level
         potion_colors[name] = (*total, count)
   # 26.3 dropped the map_color tint: filled_map is a single flat layer and the
   # explorer maps are separate items with their own textures, so maps render
   # as normal items instead of needing a colored-layer macro.
   colorable_items = {"potion":["potion","splash_potion","lingering_potion","tipped_arrow"],"star":["firework_star"]}
   init_data = []
   for name,values in hardcoded_items.items():
      write_json({"values":list(sorted(values.keys()))}, f'datapack/data/ethan-arrowood.shulker_preview/tags/item/special_render/{name}.json')
      special_render_tag.append(f'#ethan-arrowood.shulker_preview:special_render/{name}')
      for item,color in values.items():
         if isinstance(color, tuple):
            init_data.append(f'"minecraft:{item}":{{base:"{color_hex(color[0])}",overlay:"{color_hex(color[1])}"}}')
         else:
            init_data.append(f'"minecraft:{item}":{{color:"{color_hex(color)}"}}')
   special_render_tag.append("#minecraft:cauldron_can_remove_dye")
   for kind,items in colorable_items.items():
      if len(items) > 1:
         write_json({"values":list(sorted(items))}, f'datapack/data/ethan-arrowood.shulker_preview/tags/item/special_render/{kind}.json')
         special_render_tag.append(f'#ethan-arrowood.shulker_preview:special_render/{kind}')
      else:
         special_render_tag.extend(items)
   init_data = ','.join(init_data)
   all_hex = ','.join([f'"{x:02x}"' for x in range(0, 256)])
   potion_data = ','.join([f'"minecraft:{x}":[{y[0]},{y[1]},{y[2]},{y[3]}]' for x,y in potion_colors.items()])
   dye_map = {"white":"#f9fffe","orange":"#f9801d","magenta":"#c74ebd","light_blue":"#3ab3da","yellow":"#fed83d","lime":"#80c71f","pink":"#f38baa","gray":"#474f52","light_gray":"#9d9d97","cyan":"#169c9c","purple":"#8932b8","blue":"#3c44aa","brown":"#835432","green":"#5e7c16","red":"#b02e26","black":"#1d1d21"}
   dye_data = ','.join(f'{x}:"{y}"' for x,y in dye_map.items())
   write_lines([
      '# lookup table for constructing various color-related macros',
      f'data modify storage ethan-arrowood.shulker_preview:data lookups set value {{hex:[{all_hex}],dyes:{{{dye_data}}},potions:{{{potion_data}}},colors:{{{init_data}}}}}'
   ], 'datapack/data/ethan-arrowood.shulker_preview/function/meta/initialize_data.mcfunction')
   trim_materials = {'amethyst':'#c98ff3','copper':'#e3826c','diamond':('#cbfff5','#15b3a1'),'emerald':'#82f6ad','gold':('#fffd90','#c29c2a'),'iron':('#c5d2d4','#a2b0b3'),'lapis':'#416e97','netherite':('#5a575a','#2e2829'),'quartz':'#f2efed','redstone':'#e62008'}
   trim_patterns = []
   with zipfile.ZipFile(jar_path, 'r') as jar:
      with io.TextIOWrapper(jar.open('data/minecraft/tags/item/cauldron_can_remove_dye.json'), encoding='utf-8') as model_file:
         vanilla_dyeables = json.load(model_file)['values']
      def load_textures(item, model, is_override=False):
         result = []
         if model.get('generated', False):
            layer = 0
            while f'layer{layer}' in model['textures']:
               texture = with_namespace(model['textures'][f'layer{layer}'])
               if texture not in char_cache['generated']:
                  chars = new_sprite(char_cache, True)
                  if texture == 'minecraft:block/sculk_vein':
                     chars['anim_height'] = 4
                  char_cache['generated'][texture] = chars
               result.append(char_cache['generated'][texture])
               layer += 1
         else:
            appearance_hash = calculate_appearance_hash(item, model)
            if appearance_hash in char_cache['external']:
               result.append(char_cache['external'][appearance_hash][0])
            else:
               if is_override:
                  # states with a regular model don't get dumped
                  block_image = render_cube(jar, model)
               else:
                  block_image = f'../block images/{item}.png'
                  if not os.path.exists(block_image):
                     block_image = None
               if block_image is not None:
                  chars = new_sprite(char_cache, False)
                  char_cache['external'][appearance_hash] = (chars, block_image)
                  result.append(chars)
         return result
      def load_dumped_state(item, value):
         # states drawn by a special renderer have no model file, so they're dumped as separate images
         block_image = f'../block images/{item}.{value}.png'
         if not os.path.exists(block_image):
            return []
         chars = new_sprite(char_cache, False)
         char_cache['external'][hash(f'{item}.{value}')] = (chars, block_image)
         return [chars]
      for item in item_list:
         model_name = f'item/{item}'
         model = get_model(jar, model_cache, model_name)
         textures = load_textures(item, model)
         overrides = []
         for predicate,override_model in get_overrides(jar, item):
            if override_model is not None:
               override = load_textures(item, get_model(jar, model_cache, override_model), True)
            else:
               override = load_dumped_state(item, predicate[1])
            if len(override) > 0:
               overrides.append((predicate, override))
            else:
               print(f'WARNING: {item} state {predicate} not handled (shows its default look)')
         if len(textures) > 0:
            if with_namespace(item) in vanilla_dyeables:
               if item == 'leather_chestplate':
                  # its overlay texture is fully transparent
                  textures[1] = {'rows':[one_space, one_space, one_space], 'negative': ''}
               # wolf armor has a separate model with an extra layer when dyed
               dyed = [x[1] for x in overrides if x[0] == ('dyed', True)]
               add_layered_translations(with_namespace(item), dyed[0] if dyed else textures, lang, next_slot, overlay_offset)
               if dyed:
                  add_normal_translations('item', with_namespace(item), textures, lang, next_slot, small_space, overlay_offset)
            elif item in colorable_items['potion'] or item in colorable_items['star']:
               add_layered_translations(with_namespace(item), textures, lang, next_slot, overlay_offset)
            else:
               add_normal_translations('item', with_namespace(item), textures, lang, next_slot, small_space, overlay_offset)
               if len(overrides) > 0:
                  override_items[item] = [x[0] for x in overrides]
                  for num,(_,override) in enumerate(overrides):
                     add_normal_translations('override', with_namespace(item) + '.' + str(num), override, lang, next_slot, small_space, overlay_offset)
         else:
            print(f'WARNING: {item} not handled!')
      for pattern in banner_list:
         image1 = f'../block images/banner/{pattern}.png'
         image2 = f'../block images/shield/{pattern}.png'
         if os.path.exists(image1) and os.path.exists(image2):
            chars1 = new_sprite(char_cache, False)
            chars2 = new_sprite(char_cache, False)
            char_cache['external'][hash(pattern + '.banner')] = (chars1, image1)
            char_cache['external'][hash(pattern + '.shield')] = (chars2, image2)
            add_overlay_translations('banner', with_namespace(pattern), [chars1], lang, banner_overlay, '')
            add_overlay_translations('shield', with_namespace(pattern), [chars2], lang, banner_overlay, '')
         else:
            # No dumped banner/shield faces. Emit EMPTY overlay translations so
            # patterned banners/shields (and the shield base color, which uses
            # the 'base' pattern key) degrade to the plain item instead of
            # leaking raw translation keys into the tooltip.
            add_overlay_translations('banner', with_namespace(pattern), [{'rows':['', '', '']}], lang, '', '')
            add_overlay_translations('shield', with_namespace(pattern), [{'rows':['', '', '']}], lang, '', '')
            print(f'WARNING: banner pattern {pattern} not handled (degraded to base item)')
      for pattern in pot_list:
         if pattern == 'blank':
            continue
         item_name = f'{pattern}_pottery_sherd'
         image1 = f'../block images/pot/{pattern}.left.png'
         image2 = f'../block images/pot/{pattern}.right.png'
         if os.path.exists(image1) and os.path.exists(image2):
            chars1 = new_sprite(char_cache, False)
            chars2 = new_sprite(char_cache, False)
            char_cache['external'][hash(item_name + '.left')] = (chars1, image1)
            char_cache['external'][hash(item_name + '.right')] = (chars2, image2)
            add_overlay_translations('pot', with_namespace(item_name) + '.left', [chars1], lang, banner_overlay, '')
            add_overlay_translations('pot', with_namespace(item_name) + '.right', [chars2], lang, banner_overlay, '')
         else:
            # No dumped sherd faces for this pattern. Emit EMPTY overlay
            # translations (same as the blank-brick faces) so the render macro's
            # key lookup resolves to nothing. Without these keys the macro leaks
            # the raw translation string into the tooltip, corrupting the
            # negative-space layout. Net-zero advance => base pot renders cleanly.
            add_overlay_translations('pot', with_namespace(item_name) + '.left', [{'rows':['', '', '']}], lang, '', '')
            add_overlay_translations('pot', with_namespace(item_name) + '.right', [{'rows':['', '', '']}], lang, '', '')
            print(f'WARNING: pot pattern {pattern} not handled (degraded to base item)')
      add_overlay_translations('pot', 'minecraft:brick.left', [{'rows':['', '', '']}], lang, '', '')
      add_overlay_translations('pot', 'minecraft:brick.right', [{'rows':['', '', '']}], lang, '', '')
      got_pats = False
      for path in jar.namelist():
         if path.startswith('data/minecraft/trim_pattern/'):
            got_pats = True
            trim_patterns.append(path.removeprefix('data/minecraft/trim_pattern/').removesuffix('.json'))
         elif got_pats:
            break
   for armor in ('helmet', 'chestplate', 'leggings', 'boots'):
      positive = new_sprite(char_cache, True)
      add_overlay_translations('trim', armor, [positive], lang, banner_overlay, almost_next_slot)
      char_cache['generated'][f'minecraft:trims/items/{armor}_trim'] = positive
   grid = create_grid(char_cache['external'])
   for texture,sprites in char_cache['generated'].items():
      append_sprites(font, texture, {'rows':[[x] for x in sprites['rows']], 'negative':[sprites['negative']]}, sprites.get('anim_height', 1))
   if grid.size > 0:
      append_sprites(font, 'ethan-arrowood.shulker_preview:block_sheet', {'rows':[[''.join(['\u0000' if entry is None else entry[1][0]['rows'][row] for entry in grid_row]) for grid_row in grid] for row in range(0, 3)]}, 1)
   empty_row = "".join(['\u0000'] * 16)
   for row in range(0, 3):
      nums = ''.join([next_char(char_cache) for x in range(0, 10)])
      shadows = ''.join([next_char(char_cache) for x in range(0, 10)])
      negs = ''.join([next_char(char_cache) for x in range(0, 10)])
      font.append({"type": "bitmap", "file": "minecraft:font/ascii.png", "ascent": -(18 * row) - 11, "height": 8, "chars": [
         empty_row,
         empty_row,
         empty_row,
         nums + '\u0000\u0000\u0000\u0000\u0000\u0000',
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row
      ]})
      font.append({"type": "bitmap", "file": "minecraft:font/ascii.png", "ascent": -(18 * row) - 12, "height": 8, "chars": [
         empty_row,
         empty_row,
         empty_row,
         shadows + '\u0000\u0000\u0000\u0000\u0000\u0000',
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row
      ]})
      font.append({"type": "bitmap", "file": "minecraft:font/ascii.png", "ascent": -32768, "height": -8, "chars": [
         empty_row,
         empty_row,
         empty_row,
         negs + '\u0000\u0000\u0000\u0000\u0000\u0000',
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row,
         empty_row
      ]})
      # shadow has to be a separate translation so we can color it
      for num in range(1, 10):
         lang[f'ethan-arrowood.shulker_preview.number.{num}.{row}'] = tooltip_push_back + negs[num] + nums[num] + small_space
         lang[f'ethan-arrowood.shulker_preview.number_shadow.{num}.{row}'] = overlay_offset + negs[num] + shadows[num]
      for num in range(10, 100):
         d1 = num // 10
         d2 = num % 10
         lang[f'ethan-arrowood.shulker_preview.number.{num}.{row}'] = one_count_overlay + negs[d1] + negs[d2] + nums[d1] + nums[d2] + small_space
         lang[f'ethan-arrowood.shulker_preview.number_shadow.{num}.{row}'] = num_back6 + negs[d1] + negs[d2] + shadows[d1] + shadows[d2]
      dur1 = [next_char(char_cache) for _ in range(1,6)]
      dur2 = [next_char(char_cache) for _ in range(6,11)]
      dur3 = [next_char(char_cache) for _ in range(11,15)]
      durchars = [*dur1, *dur2, *dur3]
      font.append({"type":"bitmap","file":"ethan-arrowood.shulker_preview:durability.png","ascent":-18*row-15,"height":2,"chars":[''.join(dur1),''.join(dur2),''.join(dur3 + ['\u0000'])]})
      for num,char in enumerate(durchars):
         lang[f"ethan-arrowood.shulker_preview.durability.{num}.{row}"] = dura_overlay + char + two_space
      process_item = [
         '# render the base item texture',
         'data modify entity @s Item set from storage ethan-arrowood.shulker_preview:data item',
         f'execute if items entity @s contents #ethan-arrowood.shulker_preview:special_render run function ethan-arrowood.shulker_preview:render/row_{row}/special with storage ethan-arrowood.shulker_preview:data item',
         f'execute unless items entity @s contents #ethan-arrowood.shulker_preview:special_render run function ethan-arrowood.shulker_preview:render/row_{row}/simple with storage ethan-arrowood.shulker_preview:data item',
         '',
         '# render some item-specific overlays',
         f'execute if items entity @s contents #banners if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0] run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/banner_patterns',
         f'execute if items entity @s contents shield if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:base_color" run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/shield_base',
         f'execute if items entity @s contents shield if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0] run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/shield_patterns',
         f'execute if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:pot_decorations" run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/pot_patterns1',
         f'execute if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:trim" run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/armor_trim',
         '',
         '# render some generic overlays',
         '# banner bundle is last since checking the weight involves overwriting the weapon item',
         f'execute if items entity @s contents *[damage~{{damage:{{min:1}}}},max_damage] run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/durability',
         f'execute if items entity @s contents *[count~{{min:2}}] run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/count with storage ethan-arrowood.shulker_preview:data item',
         f'execute if items entity @s contents *[bundle_contents~{{items:{{size:{{min:1}}}}}}] run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/bundle_bar'
      ]
      simple_render = [
         '# macro for simple items that are just one or more uncolored layers',
         f'$data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.item.$(id).{row}",fallback:"%s",with:[{{translate:"ethan-arrowood.shulker_preview.missingno.{row}"}}]}}'
      ]
      special_render = [
         '# items that require special rendering, like model overrides or colored layers',
         '$data modify storage ethan-arrowood.shulker_preview:data item merge from storage ethan-arrowood.shulker_preview:data lookups.colors."$(id)"',
         f'execute if items entity @s contents #ethan-arrowood.shulker_preview:special_render/overrides run return run function ethan-arrowood.shulker_preview:render/row_{row}/special_render/overrides'
      ]
      for name in hardcoded_items:
         special_render.append(f'execute if items entity @s contents #ethan-arrowood.shulker_preview:special_render/{name} run return run function ethan-arrowood.shulker_preview:render/row_{row}/special_render/{name} with storage ethan-arrowood.shulker_preview:data item')
      special_render.append(f'execute if items entity @s contents #minecraft:cauldron_can_remove_dye run return run function ethan-arrowood.shulker_preview:render/row_{row}/special_render/dyeable1')
      for kind,items in colorable_items.items():
         if len(items) == 1:
            special_render.append(f'execute if items entity @s contents {items[0]} run return run function ethan-arrowood.shulker_preview:render/row_{row}/special_render/{kind}1')
         else:
            special_render.append(f'execute if items entity @s contents #ethan-arrowood.shulker_preview:special_render/{kind} run return run function ethan-arrowood.shulker_preview:render/row_{row}/special_render/{kind}1')
      write_lines(process_item, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/item.mcfunction')
      write_lines(simple_render, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/simple.mcfunction')
      write_lines(special_render, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special.mcfunction')
      write_lines([
         '# certain grass items render like normal, but with their entire texture colored',
         f'$data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.item.$(id).{row}",color:"$(color)"}}'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/grass_colored.mcfunction')
      write_lines([
         '# dyeable items can be any color, so a macro is needed',
         'data modify storage ethan-arrowood.shulker_preview:data item merge value {red:"a0",green:"65",blue:"40"}',
         'execute store success score #has_color shulker_preview store result score #color shulker_preview run data get storage ethan-arrowood.shulker_preview:data item.components."minecraft:dyed_color"',
         'execute if score #has_color shulker_preview matches 1 run function ethan-arrowood.shulker_preview:render/convert_color',
         f'function ethan-arrowood.shulker_preview:render/row_{row}/special_render/dyeable2 with storage ethan-arrowood.shulker_preview:data item',
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/dyeable1.mcfunction')
      write_lines([
         '# dyeable items render with a base layer and a colored layer',
         '# wolf armor uniquely doesn\'t render its top layer when not dyed',
         f'$execute if score #has_color shulker_preview matches 1 if items entity @s contents wolf_armor run data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.layer.$(id).0.{row}"}},{{translate:"ethan-arrowood.shulker_preview.layer.minecraft:wolf_armor.1.{row}",color:"#$(red)$(green)$(blue)"}}]',
         f'execute if score #has_color shulker_preview matches 0 if items entity @s contents wolf_armor run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.item.minecraft:wolf_armor.{row}"}}',
         f'$execute unless items entity @s contents wolf_armor run data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.layer.$(id).0.{row}",color:"#$(red)$(green)$(blue)"}},{{translate:"ethan-arrowood.shulker_preview.layer.$(id).1.{row}",color:"white"}}]'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/dyeable2.mcfunction')
      write_lines([
         '# potions can be any color, so a macro is needed',
         'data modify storage ethan-arrowood.shulker_preview:data item merge value {red:"38",green:"5d","blue":"c6"}',
         'execute store success score #has_color shulker_preview store result score #color shulker_preview run data get storage ethan-arrowood.shulker_preview:data item.components."minecraft:potion_contents".custom_color',
         'execute if score #has_color shulker_preview matches 1 run function ethan-arrowood.shulker_preview:render/convert_color',
         'execute if score #has_color shulker_preview matches 0 run function ethan-arrowood.shulker_preview:render/potion_color',
         f'function ethan-arrowood.shulker_preview:render/row_{row}/special_render/potion2 with storage ethan-arrowood.shulker_preview:data item',
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/potion1.mcfunction')
      write_lines([
         '# potions render with a base layer and a colored layer',
         f'$data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.layer.$(id).0.{row}",color:"#$(red)$(green)$(blue)"}},{{translate:"ethan-arrowood.shulker_preview.layer.$(id).1.{row}",color:"white"}}]'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/potion2.mcfunction')
      write_lines([
         '# firework stars can be any color, so a macro is needed',
         'data modify storage ethan-arrowood.shulker_preview:data item merge value {red:"8a",green:"8a","blue":"8a"}',
         'function ethan-arrowood.shulker_preview:render/star_color',
         f'function ethan-arrowood.shulker_preview:render/row_{row}/special_render/star2 with storage ethan-arrowood.shulker_preview:data item',
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/star1.mcfunction')
      write_lines([
         '# firework stars render with a base layer and a colored layer',
         f'$data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.layer.$(id).0.{row}"}},{{translate:"ethan-arrowood.shulker_preview.layer.$(id).1.{row}",color:"#$(red)$(green)$(blue)"}}]'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/star2.mcfunction')
      write_lines([
         '# render the item count numbers',
         f'$data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.number_shadow.$(count).{row}",color:"#3e3e3e"}},{{translate:"ethan-arrowood.shulker_preview.number.$(count).{row}",color:"white"}}]'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/count.mcfunction')
      write_lines([
         '# render banner patterns as overlays',
         '# first move the cursor back on top of the item, then draw the overlays, then put the cursor after the item again',
         'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {translate:"ethan-arrowood.shulker_preview.overlay"}',
         f'function ethan-arrowood.shulker_preview:render/row_{row}/overlay/banner_patterns_loop',
         'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {translate:"ethan-arrowood.shulker_preview.overlay_done"}'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/banner_patterns.mcfunction')
      write_lines([
         '# recursively render banner patterns using a macro',
         'function ethan-arrowood.shulker_preview:render/banner_color with storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0]',
         f'function ethan-arrowood.shulker_preview:render/row_{row}/overlay/banner_patterns_one with storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0]',
         'data remove storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0]',
         f'execute if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0] run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/banner_patterns_loop'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/banner_patterns_loop.mcfunction')
      write_lines([
         '# render one banner pattern with a dye-specific color',
         f'$data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.overlay.banner.$(pattern).{row}",color:"$(color)"}}'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/banner_patterns_one.mcfunction')
      write_lines([
         '# render banner patterns as overlays',
         '# first move the cursor back on top of the item, then draw the overlays, then put the cursor after the item again',
         'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {translate:"ethan-arrowood.shulker_preview.overlay"}',
         f'function ethan-arrowood.shulker_preview:render/row_{row}/overlay/shield_patterns_loop',
         'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {translate:"ethan-arrowood.shulker_preview.overlay_done"}'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/shield_patterns.mcfunction')
      write_lines([
         '# recursively render banner patterns using a macro',
         'function ethan-arrowood.shulker_preview:render/banner_color with storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0]',
         f'function ethan-arrowood.shulker_preview:render/row_{row}/overlay/shield_patterns_one with storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0]',
         'data remove storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0]',
         f'execute if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:banner_patterns"[0] run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/shield_patterns_loop'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/shield_patterns_loop.mcfunction')
      write_lines([
         '# render one banner pattern with a dye-specific color',
         f'$data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.overlay.shield.$(pattern).{row}",color:"$(color)"}}'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/shield_patterns_one.mcfunction')
      shield_base = [
         '# render the base color layer for a banner shield',
         '# since the ID is known and the palette is limited, no macro is necessary'
      ]
      for dye,color in dye_map.items():
         shield_base.append(f'execute if data storage ethan-arrowood.shulker_preview:data item.components{{"minecraft:base_color":"{dye}"}} run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.overlay"}},{{translate:"ethan-arrowood.shulker_preview.overlay.shield.minecraft:base.{row}",color:"{color}"}},{{translate:"ethan-arrowood.shulker_preview.overlay_done"}}]')
      shield_base.append('data modify storage ethan-arrowood.shulker_preview:data tooltip append value {translate:"ethan-arrowood.shulker_preview.overlay_done"}')
      write_lines(shield_base, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/shield_base.mcfunction')
      write_lines([
         '# render decorated pot patterns as overlays',
         '# only the left and front faces are visible, on the left and right, respectively',
         '# each face is an optional item stack template ({id:...}) of either a sherd or brick;',
         '# a missing face renders as brick, so default to that before reading the IDs',
         'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {translate:"ethan-arrowood.shulker_preview.overlay"}',
         'data modify storage ethan-arrowood.shulker_preview:data item merge value {left:"minecraft:brick",right:"minecraft:brick"}',
         'data modify storage ethan-arrowood.shulker_preview:data item.left set from storage ethan-arrowood.shulker_preview:data item.components."minecraft:pot_decorations".left.id',
         'data modify storage ethan-arrowood.shulker_preview:data item.right set from storage ethan-arrowood.shulker_preview:data item.components."minecraft:pot_decorations".front.id',
         f'function ethan-arrowood.shulker_preview:render/row_{row}/overlay/pot_patterns2 with storage ethan-arrowood.shulker_preview:data item',
         'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {translate:"ethan-arrowood.shulker_preview.overlay_done"}'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/pot_patterns1.mcfunction')
      write_lines([
         '# render both patterns at once with a macro',
         f'$data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.overlay.pot.$(left).left.{row}"}},{{translate:"ethan-arrowood.shulker_preview.overlay.pot.$(right).right.{row}"}}]'
      ], f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/pot_patterns2.mcfunction')
      main_trim = [
         '# render the armor trim overlay texture based on the type of armor this is'
      ]
      for armor,tag in {'helmet':'head_armor', 'chestplate':'chest_armor', 'leggings':'leg_armor', 'boots':'foot_armor'}.items():
         armor_trim = [
            '# render the armor trim overlay texture based on the material color',
            '# it\'s not as accurate as the true items which use paletted permutations',
            '# items of a matching material use a darker color as well'
         ]
         for material,color in trim_materials.items():
            if isinstance(color, tuple):
               armor_trim.append(f'execute if data storage ethan-arrowood.shulker_preview:data item.components{{"minecraft:trim":{{material:"minecraft:{material}"}}}} if items entity @s contents #ethan-arrowood.shulker_preview:armor_material/{material} run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.overlay"}},{{translate:"ethan-arrowood.shulker_preview.overlay.trim.{armor}.{row}",color:"{color[1]}"}},{{translate:"ethan-arrowood.shulker_preview.overlay_done"}}]')
               armor_trim.append(f'execute if data storage ethan-arrowood.shulker_preview:data item.components{{"minecraft:trim":{{material:"minecraft:{material}"}}}} run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.overlay"}},{{translate:"ethan-arrowood.shulker_preview.overlay.trim.{armor}.{row}",color:"{color[0]}"}},{{translate:"ethan-arrowood.shulker_preview.overlay_done"}}]')
            else:
               armor_trim.append(f'execute if data storage ethan-arrowood.shulker_preview:data item.components{{"minecraft:trim":{{material:"minecraft:{material}"}}}} run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value [{{translate:"ethan-arrowood.shulker_preview.overlay"}},{{translate:"ethan-arrowood.shulker_preview.overlay.trim.{armor}.{row}",color:"{color}"}},{{translate:"ethan-arrowood.shulker_preview.overlay_done"}}]')
         write_lines(armor_trim, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/armor_trim/{armor}.mcfunction')
         main_trim.append(f'execute if items entity @s contents #{tag} run return run function ethan-arrowood.shulker_preview:render/row_{row}/overlay/armor_trim/{armor}')
      write_lines(main_trim, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/armor_trim.mcfunction')
      durability = [
         '# render the durability bar',
         '# first we get the current damage of the item, then see what the damage would be if set to a specific ratio',
         '# if the current damage is less than these thresholds, use that corresponding bar width and color',
         'execute store result score #damage shulker_preview run data get storage ethan-arrowood.shulker_preview:data item.components."minecraft:damage"'
      ]
      for n in range(0, 13):
         threshold = 1-((0.5 + n) / 13)
         r,g,b = colorsys.hsv_to_rgb((13 - n) / 13 / 3, 1, 1)
         color = color_hex(int(r*255)*256*256 + int(g*255)*256 + int(b*255))
         durability.extend([
            f'item modify entity @s contents {{type:"set_damage",damage:{threshold}}}',
            'execute store result score #threshold shulker_preview run data get entity @s Item.components."minecraft:damage"',
            f'execute if score #damage shulker_preview <= #threshold shulker_preview run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.{n}.{row}",color:"{color}"}}'
         ])
      durability.append(f'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.13.{row}"}}')
      write_lines(durability, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/durability.mcfunction')
      bundle_bar = [
         '# render the fullness bar of a bundle',
         '# set up a stack to be used in case of bundle nesting, get the weight, then check against some thresholds to get the bar width',
         'scoreboard players set #fullness shulker_preview 0',
         'data modify storage ethan-arrowood.shulker_preview:data bundle_stack set value [{fullness:0}]',
         'data modify storage ethan-arrowood.shulker_preview:data bundle_stack[0].contents set from storage ethan-arrowood.shulker_preview:data item.components."minecraft:bundle_contents"',
         'function ethan-arrowood.shulker_preview:render/bundle_weight',
         f'execute if score #fullness shulker_preview matches 64000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.0.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 59000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.1.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 54000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.2.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 48000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.3.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 43000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.4.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 38000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.5.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 32000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.6.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 27000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.7.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 22000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.8.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 16000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.9.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 11000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.10.{row}",color:"#6666ff"}}',
         f'execute if score #fullness shulker_preview matches 6000.. run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.11.{row}",color:"#6666ff"}}',
         f'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.durability.12.{row}",color:"#6666ff"}}'
      ]
      write_lines(bundle_bar, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/overlay/bundle_bar.mcfunction')
      override_fn = [
         '# these items change models based on their components, requiring special checks to render properly'
      ]
      for item,predicates in override_items.items():
         override_fn.append(f'execute if items entity @s contents {item} run return run function ethan-arrowood.shulker_preview:render/row_{row}/special_render/{item} with storage ethan-arrowood.shulker_preview:data item')
         specific_fn = [
            f'# generated from the {item} item definition'
         ]
         for num,(check,value) in enumerate(predicates):
            if check == 'charge_type':
               test = 'if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:charged_projectiles"[0]'
               rocket = 'data storage ethan-arrowood.shulker_preview:data item.components."minecraft:charged_projectiles"[{id:"minecraft:firework_rocket"}]'
               test += f' if {rocket}' if value == 'rocket' else f' unless {rocket}'
            elif check == 'broken':
               # items count as broken one point before their durability runs out
               test = 'if items entity @s contents *[damage~{durability:{max:1}}]'
            else:
               test = f'if data storage ethan-arrowood.shulker_preview:data item.components."minecraft:block_state"{{{check}:"{value}"}}'
            specific_fn.append(f'execute {test} run return run data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.override.minecraft:{item}.{num}.{row}"}}')
         specific_fn.append(f'data modify storage ethan-arrowood.shulker_preview:data tooltip append value {{translate:"ethan-arrowood.shulker_preview.item.minecraft:{item}.{row}"}}')
         write_lines(specific_fn, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/{item}.mcfunction')
      write_lines(override_fn, f'datapack/data/ethan-arrowood.shulker_preview/function/render/row_{row}/special_render/overrides.mcfunction')
   if grid.size > 0:
      grid_image = create_image(grid, 64)
      grid_image.save('resourcepack/assets/ethan-arrowood.shulker_preview/textures/block_sheet.png', 'PNG')
   write_json(lang, 'resourcepack/assets/ethan-arrowood.shulker_preview/lang/en_us.json')
   write_json({"providers":font}, 'resourcepack/assets/ethan-arrowood.shulker_preview/font/preview.json')
   write_json({"values":special_render_tag}, 'datapack/data/ethan-arrowood.shulker_preview/tags/item/special_render.json')
   write_json({"values":list(sorted(override_items.keys()))}, 'datapack/data/ethan-arrowood.shulker_preview/tags/item/special_render/overrides.json')
   shutil.make_archive(f'Shulker Preview Data Pack ({export_version})', 'zip', 'datapack')
   shutil.make_archive(f'Shulker Preview Resource Pack ({export_version})', 'zip', 'resourcepack')
   shutil.make_archive(f'Shulker Preview Dark Theme ({export_version})', 'zip', 'resourcepack_dark')

def download_json(url, path):
   if os.path.exists(path):
      with open(path, 'r', encoding='utf-8') as file:
         return json.load(file)
   data = urllib.request.urlopen(url).read()
   os.makedirs(os.path.dirname(path), exist_ok=True)
   with open(path, 'wb') as file:
      file.write(data)
   return json.loads(data)

def calculate_appearance_hash(item, model):
   if len(model.get('elements', {})) == 0:
      return hash(item)
   return hash((json.dumps(model['textures']), json.dumps(model['elements'])))

def color_hex(int_color):
   return f'#{format(int_color, '06x')}'

def add_layered_translations(name, textures, lang, next_slot, overlay_offset):
   result = []
   for row in range(0, 3):
      sub = []
      for layernum,layer in enumerate(textures):
         key = f'ethan-arrowood.shulker_preview.layer.{name}.{layernum}.{row}'
         text = layer['rows'][row] + layer['negative']
         if layernum == len(textures) - 1:
            text += next_slot
         else:
            text += overlay_offset
         lang[key] = text
         sub.append(key)
      result.append(sub)
   return result

def add_overlay_translations(kind, name, textures, lang, back, forth):
   result = []
   for row in range(0, 3):
      key = f'ethan-arrowood.shulker_preview.overlay.{kind}.{name}.{row}'
      value = back
      for layer in textures:
         if 'negative' in layer:
            value += layer['rows'][row] + layer['negative']
         else:
            value += layer['rows'][row]
      value += forth
      lang[key] = value
      result.append(key)
   return result

def add_normal_translations(kind, name, textures, lang, next_slot, one_space, small_back):
   result = []
   for row in range(0, 3):
      key = f'ethan-arrowood.shulker_preview.{kind}.{name}.{row}'
      value = ''
      negatives = False
      for i,layer in enumerate(textures):
         if 'negative' in layer:
            value += layer['rows'][row] + layer['negative']
            negatives = True
         else:
            value += layer['rows'][row]
         if i < len(textures)-1:
            value += small_back
      if negatives:
         value += next_slot
      else:
         value += one_space
      lang[key] = value
      result.append(key)
   return result

def append_sprites(font, texture, sprite_chars, anim_height):
   for row in range(0, 3):
      result = list(sprite_chars['rows'][row])
      for _ in range(1, anim_height):
         result.append('\u0000' * len(result[0]))
      font.append({"type":"bitmap","file":f'{texture}.png',"ascent":-2 + (row * -18),"height":16,"chars":result})
   if 'negative' in sprite_chars:
      result = list(sprite_chars['negative'])
      for _ in range(1, anim_height):
         result.append('\u0000' * len(result[0]))
      font.append({"type":"bitmap","file":f'{texture}.png',"ascent":-32768,"height":-16,"chars":result})

def create_grid(external_images):
   if not external_images:
      return numpy.empty((0, 0), dtype=object)
   size = get_dimensions(len(external_images))
   ordered = list(external_images.items())
   ordered.extend([None] * (size[0] * size[1] - len(ordered)))
   result = numpy.empty(len(ordered), dtype=object)
   result[:] = ordered
   return numpy.reshape(result, (size[1], size[0]))

def get_dimensions(area):
   width = math.ceil(math.sqrt(area))
   height = width
   if width * (height - 1) >= area:
      height -= 1
   return (width, height)

def create_image(grid, icon_size):
   dim = grid.shape
   sheet = PIL.Image.new('RGBA', (dim[1] * icon_size, dim[0] * icon_size))
   for pos,icon in numpy.ndenumerate(grid):
      if icon is None:
         continue
      x = pos[1] * icon_size
      y = pos[0] * icon_size
      source = icon[1][1]
      with (PIL.Image.open(source) if isinstance(source, str) else source).convert('RGBA') as sprite:
         for corner in (0, icon_size - 1):
            r,g,b,a = sprite.getpixel((corner, corner))
            if a == 0:
               r,g,b = (139, 139, 139)
            sprite.putpixel((corner, corner), (r, g, b, max(a, 18)))
         sheet.paste(sprite, (x, y, x + icon_size, y + icon_size))
   return sheet

def get_space(provider, cache, size):
   if size not in cache['spaces']:
      char = next_char(cache)
      provider[char] = size
      cache['spaces'][size] = char
   return cache['spaces'][size]

def new_sprite(cache, negative):
   result = {
      'rows': [next_char(cache), next_char(cache), next_char(cache)]
   }
   if negative:
      result['negative'] = next_char(cache)
   return result

# one right-to-left character makes the game reorder the whole preview, scrambling the slots around it
# skip these blocks entirely, because their unassigned characters are right-to-left too, and unicodedata doesn't say so
SKIPPED_RANGES = [
   (0x0590, 0x08ff), # Hebrew, Arabic, Syriac, Thaana, NKo, Samaritan, Mandaic
   (0x200e, 0x200f), (0x202a, 0x202e), (0x2066, 0x2069), # text direction controls
   (0xd800, 0xdfff), # surrogates
   (0xfb1d, 0xfdff), (0xfe70, 0xfeff), # Hebrew and Arabic presentation forms
]

def next_char(cache):
   char = cache['prev'] + 1
   while True:
      skip_to = next((high + 1 for low, high in SKIPPED_RANGES if low <= char <= high), None)
      if skip_to is not None:
         char = skip_to
      elif char in [0x0000, 0x000a, 0x0025, 0x00a7] or unicodedata.bidirectional(chr(char)) in ['AL', 'AN', 'R', 'NSM']:
         char += 1
      else:
         break
   cache['prev'] = char
   return chr(char)

def get_model(jar, cache, identifier):
   identifier = with_namespace(identifier)
   namespace, path = identifier.split(':')
   model_path = f'assets/{namespace}/models/{path}.json'
   fake_path = f'../cache/fake-models/{model_path}'
   if os.path.exists(fake_path):
      with open(fake_path, 'r', encoding='utf-8') as model_file:
         model = json.load(model_file)
   else:
      # In 26.1, many block items no longer have item/ models; fall back to block/ models
      item_name = path.removeprefix('item/')
      fallbacks = [
         model_path,
         f'assets/{namespace}/models/block/{item_name}.json',
         f'assets/{namespace}/models/block/{item_name}_inventory.json',
      ]
      model = None
      for candidate in fallbacks:
         try:
            with io.TextIOWrapper(jar.open(candidate), encoding='utf-8') as model_file:
               model = json.load(model_file)
            break
         except KeyError:
            continue
      if model is None:
         model = {}
   if 'textures' not in model:
      model['textures'] = {}
   parent_name = model.get('parent')
   if parent_name is not None:
      parent_name = with_namespace(parent_name)
      if parent_name == 'minecraft:builtin/generated':
         model['generated'] = True
      elif not parent_name.startswith('minecraft:builtin/'):
         parent = get_model(jar, cache, parent_name)
         if parent.get('generated', False):
            model['generated'] = True
         for key,value in parent['textures'].items():
            if key not in model['textures']:
               model['textures'][key] = value
         if 'elements' in parent and 'elements' not in model:
            model['elements'] = parent['elements']
   cache[identifier] = model
   return model

def get_overrides(jar, item):
   # find the models an item can switch to based on its components, as ((check, value), model) pairs
   # the model is None if it's not a regular model file
   with io.TextIOWrapper(jar.open(f'assets/minecraft/items/{item}.json'), encoding='utf-8') as file:
      node = json.load(file)['model']
   result = []
   def add(check, value, submodel):
      result.append(((check, value), submodel.get('model') if submodel['type'] == 'minecraft:model' else None))
   while True:
      kind = node['type']
      prop = node.get('property')
      if kind == 'minecraft:condition':
         if prop == 'minecraft:broken':
            add('broken', True, node['on_true'])
         elif prop == 'minecraft:has_component' and node['component'] == 'minecraft:dyed_color':
            add('dyed', True, node['on_true'])
         # any other condition is about how the item is being used, so it never applies in a box
         node = node['on_false']
      elif kind == 'minecraft:select':
         if prop in ('minecraft:block_state', 'minecraft:charge_type'):
            check = node['block_state_property'] if prop == 'minecraft:block_state' else 'charge_type'
            for case in node['cases']:
               for value in case['when'] if isinstance(case['when'], list) else [case['when']]:
                  if case['model'] != node.get('fallback'):
                     add(check, value, case['model'])
         # trims are rendered as overlays, and the rest depend on the world or the viewer
         if 'fallback' not in node:
            return result
         node = node['fallback']
      else:
         return result

def render_cube(jar, model):
   # draw a full block the way the inventory does, matching the dumped block images
   # each face has a shade and the screen positions of its texture's top left, top right, and bottom left corners
   elements = model.get('elements', [])
   if len(elements) != 1 or elements[0]['from'] != [0, 0, 0] or elements[0]['to'] != [16, 16, 16]:
      return None
   x, y, h = 20 * math.sqrt(2), 10 * math.sqrt(2), 20 * math.sqrt(3)
   top = 32 - h / 2
   faces = {
      'up': (1, (32 + x, top), (32, top + y), (32, top - y)),
      'north': (0.4, (32, top + y), (32 + x, top), (32, top + y + h)),
      'east': (0.65, (32 - x, top), (32, top + y), (32 - x, top + h))
   }
   rows, columns = numpy.mgrid[0:64, 0:64] + 0.5
   result = numpy.zeros((64, 64, 4), dtype=numpy.uint8)
   for face,(shade,origin,right,down) in faces.items():
      texture = elements[0]['faces'][face]['texture']
      while texture.startswith('#'):
         texture = model['textures'][texture[1:]]
      namespace, path = with_namespace(texture).split(':')
      with jar.open(f'assets/{namespace}/textures/{path}.png') as file:
         pixels = numpy.array(PIL.Image.open(file).convert('RGBA'))
      to_texture = numpy.linalg.inv([[right[0] - origin[0], down[0] - origin[0]], [right[1] - origin[1], down[1] - origin[1]]])
      dx, dy = columns - origin[0], rows - origin[1]
      u = numpy.floor((to_texture[0][0] * dx + to_texture[0][1] * dy) * pixels.shape[1]).astype(int)
      v = numpy.floor((to_texture[1][0] * dx + to_texture[1][1] * dy) * pixels.shape[0]).astype(int)
      inside = (u >= 0) & (u < pixels.shape[1]) & (v >= 0) & (v < pixels.shape[0])
      result[inside] = numpy.rint(pixels[v[inside], u[inside]] * [shade, shade, shade, 1])
   return PIL.Image.fromarray(result)

def with_namespace(identifier):
   if ':' in identifier:
      return identifier
   return f'minecraft:{identifier}'

def write_json(data, path):
   os.makedirs(os.path.dirname(path), exist_ok=True)
   with open(path, 'w', encoding='utf-8') as file:
      json.dump(data, file, indent=3, ensure_ascii=True)

def write_lines(lines, path):
   os.makedirs(os.path.dirname(path), exist_ok=True)
   with open(path, 'w', encoding='utf-8') as file:
      for line in lines:
         file.write(line + '\n')

if __name__ == '__main__':
   main()
