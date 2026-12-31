import io
import posixpath
import uuid
from decimal import Decimal
from fastapi import APIRouter, Depends, File, Form, Query, Request, Response, UploadFile
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_current_user, get_optional_user, require_permission
from app.core.exceptions import conflict, forbidden, not_found, unprocessable
from app.core.security import utcnow, verify_hls_token
from app.models.catalog import Category, Course, CourseReview, CourseVersion, Lesson, LessonResource, Module
from app.models.comms_rpt import CourseFaq
from app.models.iam import User
from app.models.learning import Enrollment
from app.models.media_quiz import MediaAsset, Quiz, VideoTranscodeJob
from app.services.arq_enqueue import enqueue_arq_job
from app.services.audit_service import write_audit_log
from app.services.storage_service import build_object_key, get_object_bytes, put_object_bytes, validate_upload
from app.services.video_service import is_user_enrolled_or_staff, issue_signed_playback_url, queue_transcode_job, record_watch_event

router = APIRouter(tags=["Curriculum & Media"])


class CategoryIn(BaseModel):
    slug: str = Field(min_length=2, max_length=80)
    name_en: str = Field(min_length=1, max_length=120)
    name_kh: str = Field(min_length=1, max_length=120)
    icon: str | None = "BookOpen"
    sort_order: int = 0
    is_active: bool = True


class CourseIn(BaseModel):
    category_id: uuid.UUID
    instructor_id: uuid.UUID | None = None
    slug: str = Field(min_length=3, max_length=140)
    title_en: str
    title_kh: str
    summary_en: str = ""
    summary_kh: str = ""
    description_en: str | None = None
    description_kh: str | None = None
    level: str = "beginner"
    price_usd: Decimal = Decimal("0.00")
    is_free: bool = False
    thumbnail_url: str | None = None
    certificate_enabled: bool = True


class ModuleIn(BaseModel):
    course_id: uuid.UUID
    title_en: str
    title_kh: str
    sort_order: int = 0


class LessonIn(BaseModel):
    module_id: uuid.UUID
    title_en: str
    title_kh: str
    type: str = "video"
    video_url_or_key: str | None = None
    media_asset_id: uuid.UUID | None = None
    duration_secs: int = 0
    content_en: str | None = None
    content_kh: str | None = None
    attachment_url: str | None = None
    is_free_preview: bool = False
    is_required: bool = True
    sort_order: int = 0


class ReorderIn(BaseModel):
    ordered_ids: list[uuid.UUID]


class ReviewIn(BaseModel):
    course_id: uuid.UUID
    rating: int = Field(ge=1, le=5)
    comment: str | None = None


class TelemetryIn(BaseModel):
    lesson_id: uuid.UUID
    session_id: uuid.UUID
    position_secs: int = 0
    playback_rate: str = "1.00"
    rendition: str | None = None
    event_type: str = "heartbeat"


# ---------------- Categories ----------------
@router.post("/categories", status_code=201)
async def create_category(body: CategoryIn, principal: Principal = Depends(require_permission("CAT", "C")), db: AsyncSession = Depends(get_db)):
    if not body.name_en.strip() or not body.name_kh.strip():
        raise unprocessable("BILINGUAL_TEXT_REQUIRED", "Both English and Khmer category names are required")
    dup = await db.execute(select(Category).where(Category.slug == body.slug.strip().lower()))
    if dup.scalar_one_or_none():
        raise conflict("DUPLICATE_SLUG", "Category slug already exists")
    cat = Category(slug=body.slug.strip().lower(), name_en=body.name_en.strip(), name_kh=body.name_kh.strip(), icon=body.icon, sort_order=body.sort_order, is_active=body.is_active, created_by=principal.user_id)
    db.add(cat)
    await db.commit()
    await db.refresh(cat)
    return {"id": str(cat.id), "slug": cat.slug, "name_en": cat.name_en, "name_kh": cat.name_kh, "sort_order": cat.sort_order}


@router.patch("/categories/{cat_id}")
async def update_category(cat_id: uuid.UUID, body: CategoryIn, principal: Principal = Depends(require_permission("CAT", "U")), db: AsyncSession = Depends(get_db)):
    cat = (await db.execute(select(Category).where(Category.id == cat_id))).scalar_one_or_none()
    if not cat:
        raise not_found("NOT_FOUND", "Category not found")
    cat.slug = body.slug.strip().lower()
    cat.name_en = body.name_en.strip()
    cat.name_kh = body.name_kh.strip()
    cat.icon = body.icon
    cat.sort_order = body.sort_order
    cat.is_active = body.is_active
    await db.commit()
    return {"status": "ok", "id": str(cat.id)}


@router.delete("/categories/{cat_id}", status_code=204)
async def delete_category(cat_id: uuid.UUID, principal: Principal = Depends(require_permission("CAT", "D")), db: AsyncSession = Depends(get_db)):
    cat = (await db.execute(select(Category).where(Category.id == cat_id))).scalar_one_or_none()
    if not cat:
        raise not_found("NOT_FOUND", "Category not found")
    used = (await db.execute(select(func.count(Course.id)).where(Course.category_id == cat.id))).scalar_one()
    if used > 0:
        raise conflict("IN_USE", "Category has linked courses and cannot be deleted")
    await db.delete(cat)
    await db.commit()


# ---------------- Courses (Admin & Instructor) ----------------
@router.get("/courses")
async def list_courses(principal: Principal = Depends(require_permission("CUR", "V")), db: AsyncSession = Depends(get_db)):
    stmt = select(Course).order_by(Course.created_at.desc())
    if principal.record_scope == "assigned" and not principal.is_super_admin:
        stmt = stmt.where(Course.instructor_id == principal.user_id)
    rows = (await db.execute(stmt)).scalars().all()
    cats = {c.id: c.name_en for c in (await db.execute(select(Category))).scalars().all()}
    return [
        {
            "id": str(c.id), "slug": c.slug, "title_en": c.title_en, "title_kh": c.title_kh,
            "summary_en": c.summary_en, "summary_kh": c.summary_kh, "category_id": str(c.category_id),
            "category_name": cats.get(c.category_id, "—"), "instructor_id": str(c.instructor_id),
            "level": c.level, "price_usd": f"{Decimal(c.price_usd):.2f}", "is_free": c.is_free,
            "status": c.status, "certificate_enabled": c.certificate_enabled,
            "enrolled_count": c.enrolled_count, "avg_rating": f"{Decimal(c.avg_rating):.2f}",
            "row_version": c.row_version,
        }
        for c in rows
    ]


@router.get("/courses/reviews")
async def list_reviews_admin(principal: Principal = Depends(require_permission("CUR", "V")), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(CourseReview, Course.title_en, User.full_name)
            .join(Course, Course.id == CourseReview.course_id)
            .join(User, User.id == CourseReview.user_id)
            .order_by(CourseReview.created_at.desc())
            .limit(200)
        )
    ).all()
    return [
        {
            "id": str(r.id), "course_id": str(r.course_id), "course_title": ctitle,
            "user_id": str(r.user_id), "student_name": uname, "rating": r.rating,
            "comment": r.comment, "is_published": r.is_published,
            "created_at": r.created_at.isoformat(),
        }
        for r, ctitle, uname in rows
    ]


@router.get("/courses/{course_id}")
async def get_course(course_id: uuid.UUID, principal: Principal = Depends(require_permission("CUR", "V")), db: AsyncSession = Depends(get_db)):
    c = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if not c:
        raise not_found("COURSE_NOT_FOUND", "Course not found")
    if principal.record_scope == "assigned" and c.instructor_id != principal.user_id and not principal.is_super_admin:
        raise not_found("COURSE_NOT_FOUND", "Course not found")

    mods = (await db.execute(select(Module).where(Module.course_id == c.id).order_by(Module.sort_order.asc()))).scalars().all()
    modules_out = []
    for m in mods:
        ls = (await db.execute(select(Lesson).where(Lesson.module_id == m.id).order_by(Lesson.sort_order.asc()))).scalars().all()
        lessons_out = []
        for l in ls:
            qz = (await db.execute(select(Quiz).where(Quiz.lesson_id == l.id))).scalar_one_or_none()
            lessons_out.append({
                "id": str(l.id), "module_id": str(l.module_id), "title_en": l.title_en, "title_kh": l.title_kh,
                "type": l.type, "video_url_or_key": l.video_url_or_key, "duration_secs": l.duration_secs,
                "content_en": l.content_en, "content_kh": l.content_kh, "attachment_url": l.attachment_url,
                "is_free_preview": l.is_free_preview, "is_required": l.is_required, "sort_order": l.sort_order,
                "quiz_id": str(qz.id) if qz else None,
            })
        modules_out.append({"id": str(m.id), "title_en": m.title_en, "title_kh": m.title_kh, "sort_order": m.sort_order, "lessons": lessons_out})

    return {
        "id": str(c.id), "slug": c.slug, "category_id": str(c.category_id), "instructor_id": str(c.instructor_id),
        "title_en": c.title_en, "title_kh": c.title_kh, "summary_en": c.summary_en, "summary_kh": c.summary_kh,
        "description_en": c.description_en, "description_kh": c.description_kh, "level": c.level,
        "price_usd": f"{Decimal(c.price_usd):.2f}", "is_free": c.is_free, "thumbnail_url": c.thumbnail_url,
        "status": c.status, "certificate_enabled": c.certificate_enabled, "row_version": c.row_version,
        "modules": modules_out,
    }


@router.post("/courses", status_code=201)
async def create_course(body: CourseIn, principal: Principal = Depends(require_permission("CUR", "C")), db: AsyncSession = Depends(get_db)):
    if body.is_free and Decimal(body.price_usd) > 0:
        raise unprocessable("INVALID_PRICE", "Free course must have price_usd = 0")
    dup = await db.execute(select(Course).where(Course.slug == body.slug.strip().lower()))
    if dup.scalar_one_or_none():
        raise conflict("DUPLICATE_SLUG", "Course slug already exists")
    c = Course(
        category_id=body.category_id,
        instructor_id=body.instructor_id or principal.user_id,
        slug=body.slug.strip().lower(),
        title_en=body.title_en.strip(),
        title_kh=body.title_kh.strip(),
        summary_en=body.summary_en.strip(),
        summary_kh=body.summary_kh.strip(),
        description_en=body.description_en,
        description_kh=body.description_kh,
        level=body.level if body.level in ("beginner", "intermediate", "advanced") else "beginner",
        price_usd=Decimal("0.0000") if body.is_free else Decimal(body.price_usd),
        is_free=body.is_free,
        thumbnail_url=body.thumbnail_url,
        certificate_enabled=body.certificate_enabled,
        status="draft",
        created_by=principal.user_id,
    )
    db.add(c)
    await db.commit()
    await db.refresh(c)
    return {"id": str(c.id), "slug": c.slug, "status": c.status}


@router.patch("/courses/{course_id}")
async def update_course(course_id: uuid.UUID, body: CourseIn, principal: Principal = Depends(require_permission("CUR", "U")), db: AsyncSession = Depends(get_db)):
    c = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if not c:
        raise not_found("COURSE_NOT_FOUND", "Course not found")
    if body.is_free and Decimal(body.price_usd) > 0:
        raise unprocessable("INVALID_PRICE", "Free course must have price_usd = 0")
    c.category_id = body.category_id
    c.title_en = body.title_en.strip()
    c.title_kh = body.title_kh.strip()
    c.summary_en = body.summary_en.strip()
    c.summary_kh = body.summary_kh.strip()
    c.description_en = body.description_en
    c.description_kh = body.description_kh
    c.level = body.level
    c.is_free = body.is_free
    c.price_usd = Decimal("0.0000") if body.is_free else Decimal(body.price_usd)
    c.thumbnail_url = body.thumbnail_url
    c.certificate_enabled = body.certificate_enabled
    c.row_version = (c.row_version or 1) + 1
    await db.commit()
    return {"status": "ok", "id": str(c.id), "row_version": c.row_version}


@router.post("/courses/{course_id}/publish")
async def publish_course(course_id: uuid.UUID, principal: Principal = Depends(require_permission("CUR", "P")), db: AsyncSession = Depends(get_db)):
    c = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if not c:
        raise not_found("COURSE_NOT_FOUND", "Course not found")
    if not c.title_en.strip() or not c.title_kh.strip():
        raise unprocessable("BILINGUAL_TEXT_REQUIRED", "Both English and Khmer course titles are required before publishing")
    mods = (await db.execute(select(Module).where(Module.course_id == c.id))).scalars().all()
    if not mods:
        raise unprocessable("COURSE_INCOMPLETE", "Course must contain at least one module to publish")
    lesson_cnt = (await db.execute(select(func.count(Lesson.id)).where(Lesson.module_id.in_([m.id for m in mods])))).scalar_one()
    if lesson_cnt == 0:
        raise unprocessable("COURSE_INCOMPLETE", "Course must contain at least one lesson to publish")

    c.status = "published"
    c.published_at = utcnow()
    last_v = (await db.execute(select(func.coalesce(func.max(CourseVersion.version_no), 0)).where(CourseVersion.course_id == c.id))).scalar_one()
    db.add(CourseVersion(course_id=c.id, version_no=int(last_v) + 1, snapshot_json={"title_en": c.title_en, "title_kh": c.title_kh, "price_usd": str(c.price_usd)}, published_by=principal.user_id))
    await write_audit_log(db, "course.published", user_id=principal.user_id, entity_type="courses", entity_id=c.id, after_json={"version_no": int(last_v) + 1})
    await db.commit()
    return {"status": "published", "version_no": int(last_v) + 1}


@router.post("/courses/{course_id}/archive")
async def archive_course(course_id: uuid.UUID, principal: Principal = Depends(require_permission("CUR", "M")), db: AsyncSession = Depends(get_db)):
    c = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if not c:
        raise not_found("COURSE_NOT_FOUND", "Course not found")
    c.status = "archived"
    await write_audit_log(db, "course.archived", user_id=principal.user_id, entity_type="courses", entity_id=c.id)
    await db.commit()
    return {"status": "archived"}


@router.post("/courses/{course_id}/unpublish")
async def unpublish_course(course_id: uuid.UUID, principal: Principal = Depends(require_permission("CUR", "M")), db: AsyncSession = Depends(get_db)):
    c = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if not c:
        raise not_found("COURSE_NOT_FOUND", "Course not found")
    c.status = "draft"
    await db.commit()
    return {"status": "draft"}


# ---------------- Modules & Lessons ----------------
@router.post("/modules", status_code=201)
async def create_module(body: ModuleIn, principal: Principal = Depends(require_permission("CUR", "C")), db: AsyncSession = Depends(get_db)):
    m = Module(course_id=body.course_id, title_en=body.title_en.strip(), title_kh=body.title_kh.strip(), sort_order=body.sort_order, created_by=principal.user_id)
    db.add(m)
    await db.commit()
    await db.refresh(m)
    return {"id": str(m.id), "course_id": str(m.course_id), "title_en": m.title_en, "title_kh": m.title_kh, "sort_order": m.sort_order}


@router.post("/modules/reorder")
async def reorder_modules(body: ReorderIn, principal: Principal = Depends(require_permission("CUR", "M")), db: AsyncSession = Depends(get_db)):
    for idx, mid in enumerate(body.ordered_ids):
        m = (await db.execute(select(Module).where(Module.id == mid))).scalar_one_or_none()
        if m:
            m.sort_order = idx
    await db.commit()
    return {"status": "ok", "count": len(body.ordered_ids)}


@router.post("/lessons", status_code=201)
async def create_lesson(body: LessonIn, principal: Principal = Depends(require_permission("CUR", "C")), db: AsyncSession = Depends(get_db)):
    if body.type == "quiz" and body.is_free_preview:
        raise unprocessable("INVALID_PREVIEW_TYPE", "Quiz lessons cannot be marked as free preview")
    l = Lesson(
        module_id=body.module_id, title_en=body.title_en.strip(), title_kh=body.title_kh.strip(),
        type=body.type, video_url_or_key=body.video_url_or_key, media_asset_id=body.media_asset_id,
        duration_secs=max(0, body.duration_secs), content_en=body.content_en, content_kh=body.content_kh,
        attachment_url=body.attachment_url, is_free_preview=body.is_free_preview, is_required=body.is_required,
        sort_order=body.sort_order, created_by=principal.user_id,
    )
    db.add(l)
    await db.flush()
    if l.type == "quiz":
        db.add(Quiz(lesson_id=l.id, passing_score_pct=Decimal("80.00"), max_attempts=3, is_required_for_cert=True))
    await db.commit()
    await db.refresh(l)
    return {"id": str(l.id), "module_id": str(l.module_id), "title_en": l.title_en, "type": l.type}


@router.patch("/lessons/{lesson_id}")
async def update_lesson(lesson_id: uuid.UUID, body: LessonIn, principal: Principal = Depends(require_permission("CUR", "U")), db: AsyncSession = Depends(get_db)):
    l = (await db.execute(select(Lesson).where(Lesson.id == lesson_id))).scalar_one_or_none()
    if not l:
        raise not_found("LESSON_NOT_FOUND", "Lesson not found")
    if body.type == "quiz" and body.is_free_preview:
        raise unprocessable("INVALID_PREVIEW_TYPE", "Quiz lessons cannot be marked as free preview")
    l.title_en = body.title_en.strip()
    l.title_kh = body.title_kh.strip()
    l.type = body.type
    l.video_url_or_key = body.video_url_or_key
    l.duration_secs = max(0, body.duration_secs)
    l.content_en = body.content_en
    l.content_kh = body.content_kh
    l.attachment_url = body.attachment_url
    l.is_free_preview = body.is_free_preview
    l.is_required = body.is_required
    l.sort_order = body.sort_order
    await db.commit()
    return {"status": "ok", "id": str(l.id)}


@router.delete("/lessons/{lesson_id}", status_code=204)
async def delete_lesson(lesson_id: uuid.UUID, principal: Principal = Depends(require_permission("CUR", "D")), db: AsyncSession = Depends(get_db)):
    l = (await db.execute(select(Lesson).where(Lesson.id == lesson_id))).scalar_one_or_none()
    if not l:
        raise not_found("LESSON_NOT_FOUND", "Lesson not found")
    await db.delete(l)
    await db.commit()


@router.post("/lessons/reorder")
async def reorder_lessons(body: ReorderIn, principal: Principal = Depends(require_permission("CUR", "M")), db: AsyncSession = Depends(get_db)):
    for idx, lid in enumerate(body.ordered_ids):
        l = (await db.execute(select(Lesson).where(Lesson.id == lid))).scalar_one_or_none()
        if l:
            l.sort_order = idx
    await db.commit()
    return {"status": "ok", "count": len(body.ordered_ids)}


# ---------------- Reviews & FAQs ----------------
class ReviewModerateIn(BaseModel):
    is_published: bool


class FaqIn(BaseModel):
    course_id: uuid.UUID
    question_en: str
    question_kh: str | None = None
    answer_en: str
    answer_kh: str | None = None
    sort_order: int = 0


@router.post("/courses/reviews", status_code=201)
async def submit_review(body: ReviewIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    enr = (await db.execute(select(Enrollment).where(Enrollment.user_id == principal.user_id, Enrollment.course_id == body.course_id, Enrollment.status.in_(["active", "completed"])))).scalar_one_or_none()
    if not enr:
        raise forbidden("NOT_ENROLLED", "Only enrolled students may review this course")
    existing = (await db.execute(select(CourseReview).where(CourseReview.course_id == body.course_id, CourseReview.user_id == principal.user_id))).scalar_one_or_none()
    if existing:
        existing.rating = body.rating
        existing.comment = body.comment
    else:
        db.add(CourseReview(course_id=body.course_id, user_id=principal.user_id, rating=body.rating, comment=body.comment, is_published=True))
    await db.flush()
    avg_val = (await db.execute(select(func.avg(CourseReview.rating)).where(CourseReview.course_id == body.course_id, CourseReview.is_published.is_(True)))).scalar_one()
    course = (await db.execute(select(Course).where(Course.id == body.course_id))).scalar_one()
    course.avg_rating = Decimal(str(round(float(avg_val or 0), 2)))
    await db.commit()
    return {"status": "ok", "avg_rating": f"{course.avg_rating:.2f}"}


@router.post("/courses/reviews/{review_id}/moderate")
async def moderate_review(review_id: uuid.UUID, body: ReviewModerateIn, principal: Principal = Depends(require_permission("CUR", "U")), db: AsyncSession = Depends(get_db)):
    rev = (await db.execute(select(CourseReview).where(CourseReview.id == review_id))).scalar_one_or_none()
    if not rev:
        raise not_found("NOT_FOUND", "Review not found")
    rev.is_published = body.is_published
    await db.flush()
    avg_val = (await db.execute(select(func.avg(CourseReview.rating)).where(CourseReview.course_id == rev.course_id, CourseReview.is_published.is_(True)))).scalar_one()
    course = (await db.execute(select(Course).where(Course.id == rev.course_id))).scalar_one()
    course.avg_rating = Decimal(str(round(float(avg_val or 0), 2)))
    await db.commit()
    return {"id": str(rev.id), "is_published": rev.is_published, "avg_rating": f"{course.avg_rating:.2f}"}


@router.post("/courses/faqs", status_code=201)
async def create_faq(body: FaqIn, principal: Principal = Depends(require_permission("CUR", "C")), db: AsyncSession = Depends(get_db)):
    faq = CourseFaq(
        course_id=body.course_id,
        question_en=body.question_en.strip(),
        question_kh=body.question_kh.strip() if body.question_kh else None,
        answer_en=body.answer_en.strip(),
        answer_kh=body.answer_kh.strip() if body.answer_kh else None,
        sort_order=body.sort_order,
        created_by=principal.user_id,
    )
    db.add(faq)
    await db.commit()
    await db.refresh(faq)
    return {"id": str(faq.id), "question_en": faq.question_en}


@router.delete("/courses/faqs/{faq_id}", status_code=204)
async def delete_faq(faq_id: uuid.UUID, principal: Principal = Depends(require_permission("CUR", "D")), db: AsyncSession = Depends(get_db)):
    faq = (await db.execute(select(CourseFaq).where(CourseFaq.id == faq_id))).scalar_one_or_none()
    if faq:
        await db.delete(faq)
        await db.commit()


# ---------------- Media Upload, Transcode & Protected HLS ----------------
@router.get("/media/assets")
async def list_media_assets(principal: Principal = Depends(require_permission("VID", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(MediaAsset).order_by(MediaAsset.created_at.desc()).limit(100))).scalars().all()
    return [
        {"id": str(a.id), "asset_type": a.asset_type, "provider": a.provider, "raw_object_key": a.raw_object_key, "hls_manifest_key": a.hls_manifest_key, "mime_type": a.mime_type, "size_bytes": a.size_bytes, "resolution_max": a.resolution_max, "ready_for_playback": a.ready_for_playback}
        for a in rows
    ]


@router.get("/media/transcode-jobs")
async def list_transcode_jobs(principal: Principal = Depends(require_permission("VID", "V")), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(VideoTranscodeJob, MediaAsset.raw_object_key)
            .join(MediaAsset, MediaAsset.id == VideoTranscodeJob.media_asset_id)
            .order_by(VideoTranscodeJob.created_at.desc())
            .limit(100)
        )
    ).all()
    return [
        {
            "id": str(j.id), "doc_no": j.doc_no, "media_asset_id": str(j.media_asset_id),
            "raw_object_key": obj_key, "provider": j.provider, "status": j.status,
            "error_message": j.error_message,
            "created_at": j.created_at.isoformat(),
            "completed_at": j.completed_at.isoformat() if j.completed_at else None,
        }
        for j, obj_key in rows
    ]


@router.post("/media/transcode-jobs/{job_id}/retry")
async def retry_transcode_job(job_id: uuid.UUID, principal: Principal = Depends(require_permission("VID", "P")), db: AsyncSession = Depends(get_db)):
    job = (await db.execute(select(VideoTranscodeJob).where(VideoTranscodeJob.id == job_id))).scalar_one_or_none()
    if not job:
        raise not_found("JOB_NOT_FOUND", "Transcode job not found")
    job.status = "queued"
    job.error_message = None
    await db.commit()
    await enqueue_arq_job("transcode_video_job", str(job.id))
    return {"id": str(job.id), "status": job.status}


@router.post("/media/assets/upload", status_code=201)
async def upload_media_asset(
    file: UploadFile = File(...),
    asset_type: str = Form("video"),
    course_id: str | None = Form(None),
    principal: Principal = Depends(require_permission("VID", "C")),
    db: AsyncSession = Depends(get_db),
):
    data = await file.read()
    safe_name, mime = validate_upload(file.filename or "upload.mp4", data)
    obj_key = build_object_key("media", safe_name)
    put_object_bytes(obj_key, data, content_type=mime)

    asset = MediaAsset(
        course_id=uuid.UUID(course_id) if course_id else None,
        asset_type=asset_type if asset_type in ("video", "pdf", "image", "archive") else "video",
        provider="local_minio",
        raw_object_key=obj_key,
        mime_type=mime,
        size_bytes=len(data),
        ready_for_playback=(asset_type != "video"),
        created_by=principal.user_id,
    )
    db.add(asset)
    await db.commit()
    await db.refresh(asset)
    return {"id": str(asset.id), "object_key": asset.raw_object_key, "mime_type": asset.mime_type, "size_bytes": asset.size_bytes}


@router.post("/media/assets/{asset_id}/transcode", status_code=202)
async def trigger_transcode(asset_id: uuid.UUID, principal: Principal = Depends(require_permission("VID", "P")), db: AsyncSession = Depends(get_db)):
    job = await queue_transcode_job(db, asset_id, actor_id=principal.user_id)
    return {"job_id": str(job.id), "doc_no": job.doc_no, "status": job.status, "provider": job.provider}


@router.get("/videos/{lesson_id}/playback-url")
async def get_playback_url(
    lesson_id: uuid.UUID,
    request: Request,
    principal: Principal | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    return await issue_signed_playback_url(db, lesson_id=lesson_id, principal=principal, ip_address=request.client.host if request.client else None)


@router.get("/videos/{lesson_id}/download")
async def download_lesson_attachment(
    lesson_id: uuid.UUID,
    principal: Principal | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    lesson = (await db.execute(select(Lesson).where(Lesson.id == lesson_id))).scalar_one_or_none()
    if not lesson:
        raise not_found("LESSON_NOT_FOUND", "Lesson not found")
    mod = (await db.execute(select(Module).where(Module.id == lesson.module_id))).scalar_one()
    course = (await db.execute(select(Course).where(Course.id == mod.course_id))).scalar_one()
    if not await is_user_enrolled_or_staff(db, principal, course):
        if not (lesson.is_free_preview and course.status == "published"):
            raise forbidden("NOT_ENROLLED", "You must enroll in this course to download lesson resources")

    key = lesson.attachment_url or "resources/elms_architecture.pdf"
    data = get_object_bytes(key)
    if not data:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=A4)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(48, 760, f"ICT BMC ELMS - {lesson.title_en}")
        c.setFont("Helvetica", 11)
        c.drawString(48, 730, f"Course: {course.title_en}")
        c.drawString(48, 705, f"Resource Key: {key}")
        c.showPage()
        c.save()
        data = buf.getvalue()

    fname = posixpath.basename(key) or f"lesson-{str(lesson.id)[:8]}.pdf"
    media = "application/pdf" if fname.lower().endswith(".pdf") else "application/octet-stream"
    return Response(content=data, media_type=media, headers={"Content-Disposition": f'attachment; filename="{fname}"'})


@router.get("/videos/hls/{lesson_id}/{filename}")
async def serve_signed_hls(
    lesson_id: uuid.UUID,
    filename: str,
    token: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    if "/" in filename or "\\" in filename or ".." in filename:
        raise unprocessable("INVALID_FILENAME", "Invalid HLS segment filename")
    verified = verify_hls_token(token, str(lesson_id))
    if not verified:
        raise forbidden("HLS_TOKEN_INVALID", "Signed HLS playback URL is invalid or expired")
    l = (await db.execute(select(Lesson).where(Lesson.id == lesson_id))).scalar_one_or_none()
    if not l:
        raise not_found("LESSON_NOT_FOUND", "Lesson not found")
    base_key = l.video_url_or_key or "hls/sample/master.m3u8"

    if filename.endswith(".m3u8"):
        data = get_object_bytes(base_key)
        if not data:
            return PlainTextResponse("#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:6\n#EXT-X-MEDIA-SEQUENCE:0\n#EXT-X-ENDLIST\n", media_type="application/vnd.apple.mpegurl")
        text = data.decode("utf-8", errors="ignore")
        rewritten = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "?" not in stripped:
                rewritten.append(f"{stripped}?token={token}")
            else:
                rewritten.append(line)
        return Response(content="\n".join(rewritten) + "\n", media_type="application/vnd.apple.mpegurl")

    if filename.endswith(".ts"):
        seg_key = f"{posixpath.dirname(base_key)}/{filename}".lstrip("/")
        data = get_object_bytes(seg_key)
        if not data:
            raise not_found("SEGMENT_NOT_FOUND", f"HLS segment {filename} not found")
        return Response(content=data, media_type="video/mp2t")

    raise unprocessable("INVALID_SEGMENT", "Only .m3u8 playlists and .ts segments are served")


@router.post("/videos/telemetry")
async def post_telemetry(body: TelemetryIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    evt = await record_watch_event(db, principal.user_id, body.lesson_id, body.session_id, body.position_secs, body.event_type, body.playback_rate, body.rendition)
    return {"id": str(evt.id), "status": "ok"}
