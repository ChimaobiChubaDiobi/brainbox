import re

with open('c:\\Users\\quinc\\Documents\\brainbox\\store\\templates\\store\\shop.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update the form attributes
form_target = 'id="shop-filter-form" method="GET"'
htmx_form = 'id="shop-filter-form" method="GET" hx-get="{% url \'store:filter\' %}" hx-target="#shop-catalog-container" hx-swap="outerHTML" hx-push-url="true"'
content = content.replace(form_target, htmx_form)

# Wait, if there's an action attribute?
content = content.replace('action="{% url \'store:filter\' %}" id="shop-filter-form" method="GET"', 
                          'action="{% url \'store:filter\' %}" id="shop-filter-form" method="GET" hx-get="{% url \'store:filter\' %}" hx-target="#shop-catalog-container" hx-swap="outerHTML" hx-push-url="true" hx-indicator=".pace"')

# 2. Update javascript submit to htmx trigger
content = content.replace(".submit()", ".dispatchEvent(new Event('submit', {cancelable: true, bubbles: true}))")

# 3. Add #shop-catalog-container around the grid and pagination.
# Find the start of the grid.
grid_start = '<div class="products-category rbb-product-content rbb_woo_products products flex flex-wrap -mx-6 px-[9px] overflow-hidden grid_1" style="">'
if grid_start in content:
    content = content.replace(grid_start, '<div id="shop-catalog-container">\n    ' + grid_start)
    
# Find the end of pagination to close the container
end_pagination = '</nav>\n    {% endif %}\n   </div>'
if end_pagination in content:
    content = content.replace(end_pagination, '</nav>\n    {% endif %}\n   </div>\n</div>')

# 4. Update variants to page_obj in shop.html
content = content.replace('{% for variant in variants %}', '{% for variant in page_obj %}')
content = content.replace('{% if variants|length > 12 %}', '{% if page_obj.has_next or page_obj.has_previous %}')
content = content.replace('{{ variants|length }}', '{{ page_obj.paginator.count }}')

# 5. Update the result count at the top to have the ID for OOB swapping
result_count = '<p aria-hidden="false" class="woocommerce-result-count mb-0 text-xs">'
if result_count in content:
    content = content.replace(result_count, '<p id="shop-result-count" aria-hidden="false" class="woocommerce-result-count mb-0 text-xs">')

with open('c:\\Users\\quinc\\Documents\\brainbox\\store\\templates\\store\\shop.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated shop.html for HTMX")
