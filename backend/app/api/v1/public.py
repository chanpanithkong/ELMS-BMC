from decimal import Decimal
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_optional_user
from app.core.exceptions import not_found
from app.models.adm import AcademySetting
from app.models.catalog import Category, Course, CourseReview, Lesson, Module
from app.models.commerce import Coupon
from app.models.comms_rpt import CourseFaq, InstructorProfile
from app.models.iam import User
from app.models.learning import Certificate, Enrollment
from app.models.media_quiz import Quiz
from app.services.certificate_service import lookup_public_certificate
from app.services.payment_service import get_active_exchange_rate, round_khr_100

router = APIRouter(tags=["Public Catalog & Verification"])


def _course_card(c: Course, cat: Category | None, instr: User | None, rate: Decimal) -> dict:
    khr, _ = round_khr_100(Decimal(c.price_usd) * rate)
    return {
        "id": str(c.id),
        "slug": c.slug,
        "title_en": c.title_en,
        "title_kh": c.title_kh,
        "summary_en": c.summary_en,
        "summary_kh": c.summary_kh,
        "level": c.level,
        "price_usd": f"{Decimal(c.price_usd):.2f}",
        "price_khr": str(int(khr)),
        "is_free": c.is_free,
        "thumbnail_url": c.thumbnail_url,
        "avg_rating": f"{Decimal(c.avg_rating):.2f}",
        "enrolled_count": c.enrolled_count,
        "total_duration_secs": c.total_duration_secs,
        "certificate_enabled": c.certificate_enabled,
        "category": {"slug": cat.slug, "name_en": cat.name_en, "name_kh": cat.name_kh, "icon": cat.icon} if cat else None,
        "instructor": {"full_name": instr.full_name} if instr else None,
    }


@router.get("/public/storefront")
async def public_storefront(db: AsyncSession = Depends(get_db)):
    """Zero-PII live aggregation powering frontend-web landing page directly from Admin tables."""
    rate = await get_active_exchange_rate(db)
    settings_row = (await db.execute(select(AcademySetting).limit(1))).scalar_one_or_none()
    cats = (await db.execute(select(Category).where(Category.is_active.is_(True)).order_by(Category.sort_order.asc()))).scalars().all()
    courses = (await db.execute(select(Course).where(Course.status == "published").order_by(Course.enrolled_count.desc()))).scalars().all()
    coupons = (await db.execute(select(Coupon).where(Coupon.is_active.is_(True)).limit(5))).scalars().all()

    total_students = (await db.execute(select(func.count(User.id)).where(User.role == "student"))).scalar_one()
    total_certs = (await db.execute(select(func.count(Certificate.id)).where(Certificate.status == "issued"))).scalar_one()
    cat_map = {c.id: c for c in cats}
    instr_ids = list({c.instructor_id for c in courses})
    instr_map = {}
    if instr_ids:
        instr_map = {u.id: u for u in (await db.execute(select(User).where(User.id.in_(instr_ids)))).scalars().all()}

    cat_counts = {}
    for c in courses:
        cat_counts[c.category_id] = cat_counts.get(c.category_id, 0) + 1

    return {
        "academy": {
            "name_en": settings_row.academy_name_en if settings_row else "ICT BMC Digital Academy",
            "name_kh": settings_row.academy_name_kh if settings_row else "បណ្ឌិត្យសភាឌីជីថល ICT BMC",
            "support_email": settings_row.support_email if settings_row else "support@elms.ictbmc.kh",
            "support_telegram": settings_row.support_telegram if settings_row else "@ICTBMCAcademyBot",
            "exchange_rate_khr": str(int(rate)),
        },
        "stats": {
            "published_courses": len(courses),
            "active_students": total_students,
            "certificates_issued": total_certs,
        },
        "categories": [
            {
                "id": str(cat.id),
                "slug": cat.slug,
                "name_en": cat.name_en,
                "name_kh": cat.name_kh,
                "icon": cat.icon,
                "course_count": cat_counts.get(cat.id, 0),
            }
            for cat in cats
        ],
        "featured_courses": [_course_card(c, cat_map.get(c.category_id), instr_map.get(c.instructor_id), rate) for c in courses[:12]],
        "active_promos": [
            {"code": cp.code, "discount_type": cp.discount_type, "discount_value": f"{Decimal(cp.discount_value):.0f}"}
            for cp in coupons
        ],
    }


@router.get("/categories")
async def list_public_categories(db: AsyncSession = Depends(get_db)):
    cats = (await db.execute(select(Category).where(Category.is_active.is_(True)).order_by(Category.sort_order.asc()))).scalars().all()
    return [
        {"id": str(c.id), "slug": c.slug, "name_en": c.name_en, "name_kh": c.name_kh, "icon": c.icon, "sort_order": c.sort_order, "is_active": c.is_active}
        for c in cats
    ]


@router.get("/catalog")
async def list_catalog(
    q: str | None = None,
    category: str | None = None,
    level: str | None = None,
    is_free: bool | None = None,
    sort: str = "popular",
    page: int = Query(1, ge=1),
    page_size: int = Query(24, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    rate = await get_active_exchange_rate(db)
    stmt = select(Course).where(Course.status == "published")
    if q:
        pat = f"%{q.strip()}%"
        stmt = stmt.where(or_(Course.title_en.ilike(pat), Course.title_kh.ilike(pat), Course.summary_en.ilike(pat), Course.summary_kh.ilike(pat)))
    if category:
        cat_row = (await db.execute(select(Category).where(Category.slug == category))).scalar_one_or_none()
        if cat_row:
            stmt = stmt.where(Course.category_id == cat_row.id)
    if level in ("beginner", "intermediate", "advanced"):
        stmt = stmt.where(Course.level == level)
    if is_free is not None:
        stmt = stmt.where(Course.is_free.is_(is_free))

    if sort == "price_asc":
        stmt = stmt.order_by(Course.price_usd.asc())
    elif sort == "price_desc":
        stmt = stmt.order_by(Course.price_usd.desc())
    elif sort == "rating":
        stmt = stmt.order_by(Course.avg_rating.desc())
    elif sort == "newest":
        stmt = stmt.order_by(Course.created_at.desc())
    else:
        stmt = stmt.order_by(Course.enrolled_count.desc())

    all_rows = (await db.execute(stmt)).scalars().all()
    total = len(all_rows)
    sliced = all_rows[(page - 1) * page_size : page * page_size]

    cats = {c.id: c for c in (await db.execute(select(Category))).scalars().all()}
    instrs = {u.id: u for u in (await db.execute(select(User).where(User.id.in_([c.instructor_id for c in sliced])))).scalars().all()} if sliced else {}
    return {
        "items": [_course_card(c, cats.get(c.category_id), instrs.get(c.instructor_id), rate) for c in sliced],
        "total": total,
        "page": page,
        "page_size": page_size,
        "exchange_rate_khr": str(int(rate)),
    }


@router.get("/catalog/{slug}")
async def get_catalog_detail(
    slug: str,
    principal: Principal | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    course = (await db.execute(select(Course).where(Course.slug == slug, Course.status == "published"))).scalar_one_or_none()
    if not course:
        raise not_found("COURSE_NOT_FOUND", "Course not found")

    rate = await get_active_exchange_rate(db)
    cat = (await db.execute(select(Category).where(Category.id == course.category_id))).scalar_one_or_none()
    instr = (await db.execute(select(User).where(User.id == course.instructor_id))).scalar_one_or_none()
    iprof = (await db.execute(select(InstructorProfile).where(InstructorProfile.user_id == course.instructor_id))).scalar_one_or_none()

    mods = (await db.execute(select(Module).where(Module.course_id == course.id).order_by(Module.sort_order.asc()))).scalars().all()
    syllabus = []
    for m in mods:
        ls = (await db.execute(select(Lesson).where(Lesson.module_id == m.id).order_by(Lesson.sort_order.asc()))).scalars().all()
        lessons_out = []
        for l in ls:
            qz = None
            if l.type == "quiz":
                qrow = (await db.execute(select(Quiz).where(Quiz.lesson_id == l.id))).scalar_one_or_none()
                if qrow:
                    qz = {"id": str(qrow.id), "passing_score_pct": f"{qrow.passing_score_pct:.2f}", "time_limit_mins": qrow.time_limit_mins, "max_attempts": qrow.max_attempts}
            lessons_out.append({
                "id": str(l.id),
                "title_en": l.title_en,
                "title_kh": l.title_kh,
                "type": l.type,
                "duration_secs": l.duration_secs,
                "is_free_preview": l.is_free_preview,
                "is_required": l.is_required,
                "quiz": qz,
            })
        syllabus.append({"id": str(m.id), "title_en": m.title_en, "title_kh": m.title_kh, "sort_order": m.sort_order, "lessons": lessons_out})

    faqs = (await db.execute(select(CourseFaq).where(CourseFaq.course_id == course.id).order_by(CourseFaq.sort_order.asc()))).scalars().all()
    revs = (await db.execute(select(CourseReview, User.full_name).join(User, User.id == CourseReview.user_id).where(CourseReview.course_id == course.id, CourseReview.is_published.is_(True)).order_by(CourseReview.created_at.desc()).limit(20))).all()

    enrolled = False
    enrollment_progress = "0.00"
    if principal:
        enr = (await db.execute(select(Enrollment).where(Enrollment.user_id == principal.user_id, Enrollment.course_id == course.id, Enrollment.status.in_(["active", "completed"])))).scalar_one_or_none()
        if enr:
            enrolled = True
            enrollment_progress = f"{enr.progress_pct:.2f}"

    khr, _ = round_khr_100(Decimal(course.price_usd) * rate)
    return {
        **_course_card(course, cat, instr, rate),
        "description_en": course.description_en,
        "description_kh": course.description_kh,
        "exchange_rate_khr": str(int(rate)),
        "amount_khr": str(int(khr)),
        "enrolled": enrolled,
        "enrollment_progress_pct": enrollment_progress,
        "instructor": {
            "full_name": instr.full_name if instr else "ICT BMC Faculty",
            "headline_en": iprof.headline_en if iprof else None,
            "headline_kh": iprof.headline_kh if iprof else None,
            "bio_en": iprof.bio_en if iprof else None,
            "bio_kh": iprof.bio_kh if iprof else None,
        },
        "modules": syllabus,
        "faqs": [{"id": str(f.id), "question_en": f.question_en, "question_kh": f.question_kh, "answer_en": f.answer_en, "answer_kh": f.answer_kh} for f in faqs],
        "reviews": [{"id": str(r.id), "user_name": uname, "rating": r.rating, "comment": r.comment, "created_at": r.created_at.isoformat()} for r, uname in revs],
    }


@router.get("/public/verify/{certificate_code}")
async def verify_certificate_public(
    certificate_code: str,
    request: Request,
    locale: str = Query("en"),
    db: AsyncSession = Depends(get_db),
):
    return await lookup_public_certificate(
        db=db,
        certificate_code=certificate_code,
        locale=locale,
        viewer_ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
