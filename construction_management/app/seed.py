
from datetime import datetime, timedelta

from app.db.database import SessionLocal

from app.models.User import UserModel
from app.models.ConstructionSite import ConstructionSiteModel
from app.models.SiteMember import SiteMemberModel
from app.models.WorkItem import WorkItemModel
from app.models.Comment import CommentModel
from app.models.ActivityLog import ActivityLogModel

from app.utils.security import hash_password


def seed_data():
    db = SessionLocal()

    try:
        
        db.query(CommentModel).delete(
            synchronize_session=False
        )

        db.query(ActivityLogModel).delete(
            synchronize_session=False
        )

        db.query(SiteMemberModel).delete(
            synchronize_session=False
        )

        db.query(WorkItemModel).delete(
            synchronize_session=False
        )

        db.query(ConstructionSiteModel).delete(
            synchronize_session=False
        )

        db.query(UserModel).delete(
            synchronize_session=False
        )

        db.commit()

        print("Đã xóa dữ liệu cũ")

        # =========================================================
        # 1. USERS
        # =========================================================


        admin = UserModel(
            id=1,
            email="admin@gmail.com",
            password_hash=hash_password("12345678"),
            full_name="Admin",
            role="admin",
            is_active=True
        )

        user_a = UserModel(
            id=2,
            email="nguyenvana@gmail.com",
            password_hash=hash_password("12345678"),
            full_name="Nguyen Van A",
            role="user",
            is_active=True
        )

        user_b = UserModel(
            id=3,
            email="tranvanb@gmail.com",
            password_hash=hash_password("12345678"),
            full_name="Tran Van B",
            role="user",
            is_active=True
        )

        user_c = UserModel(
            id=4,
            email="levanc@gmail.com",
            password_hash=hash_password("12345678"),
            full_name="Le Van C",
            role="user",
            is_active=True
        )

        db.add_all([
            admin,
            user_a,
            user_b,
            user_c
        ])

        db.commit()

        print("Đã tạo Users")
        print("1 - admin@gmail.com")
        print("2 - nguyenvana@gmail.com")
        print("3 - tranvanb@gmail.com")
        print("4 - levanc@gmail.com")

        # =========================================================
        # 2. CONSTRUCTION SITES
        # =========================================================
        #
        # Site 1:
        #   OWNER = user 2
        #
        # Site 2:
        #   OWNER = user 3
        #
        # Site 3:
        #   OWNER = user 4
        #

        site1 = ConstructionSiteModel(
            id=1,
            name="Công trình chung cư Hà Nội",
            description="Xây dựng khu chung cư cao tầng",
            owner_id=2
        )

        site2 = ConstructionSiteModel(
            id=2,
            name="Công trình trường học",
            description="Xây dựng trường học mới",
            owner_id=3
        )

        site3 = ConstructionSiteModel(
            id=3,
            name="Công trình trung tâm thương mại",
            description="Xây dựng trung tâm thương mại",
            owner_id=4
        )

        db.add_all([
            site1,
            site2,
            site3
        ])

        db.commit()

        print("Đã tạo Construction Sites")
        print("site_id = 1 -> Chung cư Hà Nội")
        print("site_id = 2 -> Trường học")
        print("site_id = 3 -> Trung tâm thương mại")

        # =========================================================
        # 3. SITE MEMBERS
        # =========================================================
        #
        # SITE 1:
        #   user 2 = OWNER
        #   user 3 = MEMBER
        #
        # SITE 2:
        #   user 3 = OWNER
        #   user 4 = MEMBER
        #
        # SITE 3:
        #   user 4 = OWNER
        #   user 2 = MEMBER
        #
        # user 1 (ADMIN) không thuộc công trình nào.
        #
        # user 4 không thuộc site 1.
        # => dùng user 4 để test 403 khi truy cập site 1.
        #

        site1_owner = SiteMemberModel(
            site_id=1,
            user_id=2,
            role="OWNER"
        )

        site1_member = SiteMemberModel(
            site_id=1,
            user_id=3,
            role="MEMBER"
        )

        site2_owner = SiteMemberModel(
            site_id=2,
            user_id=3,
            role="OWNER"
        )

        site2_member = SiteMemberModel(
            site_id=2,
            user_id=4,
            role="MEMBER"
        )

        site3_owner = SiteMemberModel(
            site_id=3,
            user_id=4,
            role="OWNER"
        )

        site3_member = SiteMemberModel(
            site_id=3,
            user_id=2,
            role="MEMBER"
        )

        db.add_all([
            site1_owner,
            site1_member,
            site2_owner,
            site2_member,
            site3_owner,
            site3_member
        ])

        db.commit()

        print("Đã tạo Site Members")

        # =========================================================
        # 4. WORK ITEMS - SITE 1
        # =========================================================


        now = datetime.utcnow()

        work1 = WorkItemModel(
            id=1,
            title="Thi công móng",
            description="Thi công phần móng công trình",
            status="IN_PROGRESS",
            priority="HIGH",
            due_date=now + timedelta(days=10),
            created_at=now - timedelta(days=6),
            site_id=1,
            assignee_id=3
        )

        work2 = WorkItemModel(
            id=2,
            title="Thi công tầng 1",
            description="Thi công kết cấu tầng 1",
            status="TODO",
            priority="MEDIUM",
            due_date=now + timedelta(days=20),
            created_at=now - timedelta(days=5),
            site_id=1,
            assignee_id=2
        )

        work3 = WorkItemModel(
            id=3,
            title="Thi công tầng 2",
            description="Thi công kết cấu tầng 2",
            status="TODO",
            priority="HIGH",
            due_date=now + timedelta(days=30),
            created_at=now - timedelta(days=4),
            site_id=1,
            assignee_id=3
        )

        work4 = WorkItemModel(
            id=4,
            title="Lắp đặt hệ thống điện",
            description="Lắp đặt hệ thống điện",
            status="IN_PROGRESS",
            priority="HIGH",
            due_date=now + timedelta(days=25),
            created_at=now - timedelta(days=3),
            site_id=1,
            assignee_id=2
        )

        work5 = WorkItemModel(
            id=5,
            title="Lắp đặt hệ thống nước",
            description="Lắp đặt đường ống nước",
            status="DONE",
            priority="MEDIUM",
            due_date=now - timedelta(days=2),
            created_at=now - timedelta(days=2),
            site_id=1,
            assignee_id=3
        )

        work6 = WorkItemModel(
            id=6,
            title="Sơn hoàn thiện",
            description="Sơn hoàn thiện các khu vực",
            status="TODO",
            priority="LOW",
            due_date=now + timedelta(days=40),
            created_at=now - timedelta(days=1),
            site_id=1,
            assignee_id=None
        )

        # =========================================================
        # 5. WORK ITEMS - SITE 2
        # =========================================================

        work7 = WorkItemModel(
            id=7,
            title="Thi công phòng học",
            description="Thi công các phòng học",
            status="IN_PROGRESS",
            priority="HIGH",
            due_date=now + timedelta(days=15),
            created_at=now - timedelta(days=5),
            site_id=2,
            assignee_id=4
        )

        work8 = WorkItemModel(
            id=8,
            title="Lắp đặt điện trường học",
            description="Lắp đặt hệ thống điện",
            status="TODO",
            priority="MEDIUM",
            due_date=now + timedelta(days=35),
            created_at=now - timedelta(days=2),
            site_id=2,
            assignee_id=3
        )

        # =========================================================
        # 6. WORK ITEMS - SITE 3
        # =========================================================

        work9 = WorkItemModel(
            id=9,
            title="Thi công khu thương mại",
            description="Thi công khu vực thương mại",
            status="TODO",
            priority="HIGH",
            due_date=now + timedelta(days=50),
            created_at=now - timedelta(days=3),
            site_id=3,
            assignee_id=2
        )

        work10 = WorkItemModel(
            id=10,
            title="Lắp đặt thang máy",
            description="Lắp đặt hệ thống thang máy",
            status="IN_PROGRESS",
            priority="HIGH",
            due_date=now + timedelta(days=60),
            created_at=now - timedelta(days=1),
            site_id=3,
            assignee_id=4
        )

        db.add_all([
            work1,
            work2,
            work3,
            work4,
            work5,
            work6,
            work7,
            work8,
            work9,
            work10
        ])

        db.commit()

        print("Đã tạo Work Items")

        # =========================================================
        # 7. COMMENTS
        # =========================================================
        #
        # WorkItem 1 thuộc site 1.
        #
        # user 2 và user 3 đều là member site 1
        # nên cả hai đều có thể tạo/xem comment.
        #

        comment1 = CommentModel(
            id=1,
            content="Đã hoàn thành phần chuẩn bị mặt bằng.",
            work_item_id=1,
            user_id=2,
            created_at=now - timedelta(days=2)
        )

        comment2 = CommentModel(
            id=2,
            content="Phần móng đang được thi công đúng tiến độ.",
            work_item_id=1,
            user_id=3,
            created_at=now - timedelta(days=1)
        )

        comment3 = CommentModel(
            id=3,
            content="Đã kiểm tra vật liệu xây dựng.",
            work_item_id=2,
            user_id=2,
            created_at=now
        )

        db.add_all([
            comment1,
            comment2,
            comment3
        ])

        db.commit()

        print("Đã tạo Comments")

        # =========================================================
        # 8. ACTIVITY LOGS
        # =========================================================


        log1 = ActivityLogModel(
            id=1,
            user_id=2,
            site_id=1,
            action="CREATE_SITE",
            description="Tạo công trình: Công trình chung cư Hà Nội"
        )

        log2 = ActivityLogModel(
            id=2,
            user_id=2,
            site_id=1,
            action="ADD_MEMBER",
            description="Thêm user 3 vào công trình"
        )

        log3 = ActivityLogModel(
            id=3,
            user_id=3,
            site_id=2,
            action="CREATE_SITE",
            description="Tạo công trình: Công trình trường học"
        )

        db.add_all([
            log1,
            log2,
            log3
        ])

        db.commit()

        print("Đã tạo Activity Logs")

        # =========================================================
        # HOÀN TẤT
        # =========================================================

        print()
        print("========================================")
        print("SEED THÀNH CÔNG")
        print("========================================")

    except Exception as e:
        db.rollback()
        print("SEED THẤT BẠI:", e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
