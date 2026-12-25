# these items change models based on their components, requiring special checks to render properly
execute if items entity @s contents bee_nest run return run function ethan-arrowood.shulker_preview:render/row_0/special_render/bee_nest with storage ethan-arrowood.shulker_preview:data item
execute if items entity @s contents beehive run return run function ethan-arrowood.shulker_preview:render/row_0/special_render/beehive with storage ethan-arrowood.shulker_preview:data item
execute if items entity @s contents crossbow run return run function ethan-arrowood.shulker_preview:render/row_0/special_render/crossbow with storage ethan-arrowood.shulker_preview:data item
execute if items entity @s contents elytra run return run function ethan-arrowood.shulker_preview:render/row_0/special_render/elytra with storage ethan-arrowood.shulker_preview:data item
execute if items entity @s contents light run return run function ethan-arrowood.shulker_preview:render/row_0/special_render/light with storage ethan-arrowood.shulker_preview:data item
execute if items entity @s contents test_block run return run function ethan-arrowood.shulker_preview:render/row_0/special_render/test_block with storage ethan-arrowood.shulker_preview:data item
