from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional, Dict
from app.models.category import Category
from app.models.product import Product
from app.schemas.category.category import CategoryCreate, CategoryUpdate, CategoryTreeOut, CategoryOut
from app.repositories.category_repo.category_repo import (
    create_category_repo,
    get_category_by_id_repo,
    get_all_categories_repo,
    update_category_repo,
    soft_delete_category_repo
)

def create_category_service(db: Session, category_in: CategoryCreate) -> Category:
    return create_category_repo(db, category_in)

def get_category_by_id_service(db: Session, category_id: int) -> Optional[Category]:
    return get_category_by_id_repo(db, category_id)

def get_all_categories_service(db: Session, active_only: bool = True) -> List[CategoryOut]:
    categories = get_all_categories_repo(db, active_only)
    
    # Tính số lượng sản phẩm cho mỗi danh mục
    product_counts = db.query(
        Product.category_id,
        func.count(Product.id).label('count')
    ).filter(
        Product.is_active == True
    ).group_by(Product.category_id).all()
    
    # Tạo dict để tra cứu nhanh
    counts_dict = {cat_id: count for cat_id, count in product_counts}
    
    # Chuyển đổi sang Pydantic model và gán product_count
    result = []
    for cat in categories:
        cat_out = CategoryOut.model_validate(cat)
        cat_out.product_count = counts_dict.get(cat.id, 0)
        result.append(cat_out)
    
    return result

def update_category_service(db: Session, category_id: int, category_in: CategoryUpdate) -> Optional[Category]:
    db_obj = get_category_by_id_repo(db, category_id)
    if not db_obj:
        return None
    return update_category_repo(db, db_obj, category_in)

def delete_category_service(db: Session, category_id: int) -> Optional[Category]:
    db_obj = get_category_by_id_repo(db, category_id)
    if not db_obj:
        return None
    return soft_delete_category_repo(db, db_obj)

def _get_all_descendant_ids(category_id: int, category_map: Dict[int, CategoryTreeOut]) -> List[int]:
    """
    Lấy tất cả ID của danh mục con (đệ quy)
    """
    descendant_ids = [category_id]
    category = category_map.get(category_id)
    if category and category.children:
        for child in category.children:
            descendant_ids.extend(_get_all_descendant_ids(child.id, category_map))
    return descendant_ids

def _calculate_product_counts(db: Session, category_map: Dict[int, CategoryTreeOut]) -> None:
    """
    Tính số lượng sản phẩm cho mỗi danh mục (bao gồm cả danh mục con)
    """
    # Lấy số lượng sản phẩm trực tiếp cho mỗi danh mục
    product_counts = db.query(
        Product.category_id,
        func.count(Product.id).label('count')
    ).filter(
        Product.is_active == True
    ).group_by(Product.category_id).all()
    
    # Tạo dict để tra cứu nhanh
    direct_counts = {cat_id: count for cat_id, count in product_counts}
    
    # Tính tổng số sản phẩm cho mỗi danh mục (bao gồm cả con)
    for cat_id, category in category_map.items():
        # Lấy tất cả ID của danh mục và các danh mục con
        all_ids = _get_all_descendant_ids(cat_id, category_map)
        # Tính tổng số sản phẩm
        total_count = sum(direct_counts.get(id, 0) for id in all_ids)
        category.product_count = total_count

def get_category_tree_service(db: Session, active_only: bool = True) -> List[CategoryTreeOut]:
    """
    Xây dựng cây thư mục từ danh sách phẳng các category.
    """
    categories = get_all_categories_repo(db, active_only)
    
    # Tạo map từ id sang category object
    category_map: Dict[int, CategoryTreeOut] = {}
    for cat in categories:
        # Quan trọng: tạo object Pydantic mới, đảm bảo children là list rỗng
        node = CategoryTreeOut.model_validate(cat)
        node.children = [] 
        category_map[cat.id] = node
    
    roots: List[CategoryTreeOut] = []
    
    for cat_id, cat_tree in category_map.items():
        if cat_tree.parent_id is None:
            roots.append(cat_tree)
        else:
            parent = category_map.get(cat_tree.parent_id)
            if parent:
                parent.children.append(cat_tree)
            # Không append vào roots nếu không tìm thấy cha (vì active_only)
    
    # Tính số lượng sản phẩm cho mỗi danh mục
    _calculate_product_counts(db, category_map)
                
    return roots
